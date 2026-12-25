"""Unit tests for lossless PDF image recompression in scripts/build_pdf.py."""

import io
import unittest
import zlib

import numpy as np
from pypdf import PdfReader, PdfWriter
from pypdf.generic import (ArrayObject, BooleanObject, DictionaryObject,
                           EncodedStreamObject, IndirectObject, NameObject,
                           NumberObject, StreamObject)

from scripts.build_pdf import (recompress_pdf_images_losslessly,
                               write_pdf_with_object_streams)


def _add_icc_profile(writer, num_components, payload):
    icc = EncodedStreamObject()
    comp = zlib.compress(payload, 6)
    icc._data = comp
    icc[NameObject("/N")] = NumberObject(num_components)
    icc[NameObject("/Filter")] = NameObject("/FlateDecode")
    icc[NameObject("/Length")] = NumberObject(len(comp))
    return writer._add_object(icc)


def _add_flate_image(writer, width, height, raw_bytes, colorspace,
                     *, compress_level=1, extra_entries=None):
    img = EncodedStreamObject()
    comp = zlib.compress(raw_bytes, compress_level)
    img._data = comp
    img[NameObject("/Type")] = NameObject("/XObject")
    img[NameObject("/Subtype")] = NameObject("/Image")
    img[NameObject("/Width")] = NumberObject(width)
    img[NameObject("/Height")] = NumberObject(height)
    img[NameObject("/BitsPerComponent")] = NumberObject(8)
    img[NameObject("/ColorSpace")] = colorspace
    img[NameObject("/Filter")] = NameObject("/FlateDecode")
    img[NameObject("/Length")] = NumberObject(len(comp))
    if extra_entries:
        for k, v in extra_entries.items():
            img[NameObject(k)] = v
    return writer._add_object(img)


def _attach_images_to_page(writer, named_refs):
    page = writer.add_blank_page(200, 200)
    xobjs = DictionaryObject({NameObject(name): ref for name, ref in named_refs.items()})
    page[NameObject("/Resources")] = DictionaryObject({NameObject("/XObject"): xobjs})
    return page


def _roundtrip_reader(writer, *, use_object_streams=False):
    buf = io.BytesIO()
    if use_object_streams:
        write_pdf_with_object_streams(writer, buf)
    else:
        writer.write(buf)
    buf.seek(0)
    return PdfReader(buf)


def _decode_image_pixels(img_obj):
    """Reconstruct exact RGB/Gray pixel bytes from a PdfReader image XObject."""
    raw = img_obj.get_data()
    cs = img_obj["/ColorSpace"]
    if isinstance(cs, ArrayObject) and cs[0] == "/Indexed":
        hival = int(cs[2])
        pal_obj = cs[3]
        pal_bytes = bytes(pal_obj) if isinstance(pal_obj, bytes) else pal_obj.original_bytes
        if len(pal_bytes) != 3 * (hival + 1):
            raise AssertionError(f"unexpected palette length {len(pal_bytes)} for hival={hival}")
        palette = np.frombuffer(pal_bytes, dtype=np.uint8).reshape(hival + 1, 3)
        indices = np.frombuffer(raw, dtype=np.uint8)
        return palette[indices].tobytes()
    return raw


class PdfImageCompressionTests(unittest.TestCase):
    def test_icc_n3_palette_image_converts_to_indexed_losslessly(self):
        """[/ICCBased] /N=3 <=256 colors -> /Indexed with base_cs preserved and 100% byte-exact pixels."""
        writer = PdfWriter()
        icc_ref = _add_icc_profile(writer, 3, b"sRGB-profile-v1-" + bytes(range(256)) + b"X" * 264)
        indirect_cs_ref = writer._add_object(ArrayObject([NameObject("/ICCBased"), icc_ref]))

        rng = np.random.default_rng(20260401)
        palette = rng.integers(0, 256, size=(48, 3), dtype=np.uint8)
        h, w = 96, 128
        # Build structured chart-like bands + slight noise so indexed beats 3-channel RGB clearly.
        idx_map = ((np.arange(h)[:, None] // 2 + np.arange(w)[None, :] // 4) % 48).astype(np.uint8)
        idx_map[10:80, 20:100] = rng.integers(0, 48, size=(70, 80), dtype=np.uint8)
        rgb = palette[idx_map]
        raw_rgb = rgb.tobytes()

        im_direct = _add_flate_image(
            writer, w, h, raw_rgb, ArrayObject([NameObject("/ICCBased"), icc_ref]), compress_level=6
        )
        im_indirect = _add_flate_image(
            writer, w, h, raw_rgb, indirect_cs_ref, compress_level=6
        )
        _attach_images_to_page(writer, {"/ImDirect": im_direct, "/ImIndirect": im_indirect})

        updated, saved = recompress_pdf_images_losslessly(writer)
        self.assertEqual(updated, 2)
        self.assertGreater(saved, 0)

        # Verify indirect base_cs_ref is preserved inside /Indexed for ImIndirect before serialization.
        ind_obj = writer._objects[im_indirect.idnum - 1]
        ind_cs = ind_obj.raw_get("/ColorSpace")
        self.assertIsInstance(ind_cs, ArrayObject)
        self.assertEqual(ind_cs[0], "/Indexed")
        self.assertIsInstance(ind_cs[1], IndirectObject)
        self.assertEqual(ind_cs[1].idnum, indirect_cs_ref.idnum)

        reader = _roundtrip_reader(writer)
        xobjs = reader.pages[0]["/Resources"]["/XObject"]
        for name, expect_indirect in (("/ImDirect", False), ("/ImIndirect", True)):
            img = xobjs[name]
            cs = img["/ColorSpace"]
            self.assertIsInstance(cs, ArrayObject)
            self.assertEqual(cs[0], "/Indexed")
            if expect_indirect:
                self.assertIsInstance(cs[1], IndirectObject)
            base_cs = cs[1].get_object()
            self.assertIsInstance(base_cs, ArrayObject)
            self.assertEqual(base_cs[0], "/ICCBased")
            self.assertEqual(base_cs[1].get_object()["/N"], 3)
            self.assertEqual(int(cs[2]), 47)
            self.assertEqual(_decode_image_pixels(img), raw_rgb)

    def test_icc_n3_truecolor_keeps_icc_and_selects_between_raw9_and_up9(self):
        """[/ICCBased] /N=3 >256 colors stays /ICCBased, picks up9 or raw9 optimally, 100% lossless."""
        writer = PdfWriter()
        icc_ref = _add_icc_profile(writer, 3, b"sRGB-truecolor-profile" + b"\x01" * 514)

        # Image A: smooth vertical gradient (>256 unique RGB colors) -> PNG Up predictor (up9) wins.
        h, w = 128, 128
        yy, xx = np.meshgrid(np.arange(h, dtype=np.uint8), np.arange(w, dtype=np.uint8), indexing="ij")
        grad_rgb = np.stack([(yy * 2) & 0xFF, (xx * 2) & 0xFF, ((yy + xx) & 0xFF)], axis=-1).tobytes()
        im_up = _add_flate_image(
            writer, w, h, grad_rgb, ArrayObject([NameObject("/ICCBased"), icc_ref]), compress_level=6
        )

        # Image B: >256 unique colors with horizontally structured non-correlated rows -> raw9 beats up9 and level-1.
        rng = np.random.default_rng(7)
        row_pool = rng.integers(0, 256, size=(24, 32, 3), dtype=np.uint8)
        row_ids = rng.integers(0, 24, size=128)
        raw_pref_arr = np.tile(row_pool[row_ids], (1, 4, 1))  # 128 x 128 x 3 (>700 unique colors)
        raw_pref_bytes = raw_pref_arr.tobytes()
        im_raw = _add_flate_image(
            writer, 128, 128, raw_pref_bytes, ArrayObject([NameObject("/ICCBased"), icc_ref]), compress_level=1
        )

        _attach_images_to_page(writer, {"/ImUp": im_up, "/ImRaw": im_raw})

        updated, saved = recompress_pdf_images_losslessly(writer)
        self.assertEqual(updated, 2)
        self.assertGreater(saved, 0)

        reader = _roundtrip_reader(writer)
        xobjs = reader.pages[0]["/Resources"]["/XObject"]

        img_up = xobjs["/ImUp"]
        self.assertEqual(img_up["/ColorSpace"][0], "/ICCBased")
        self.assertIn("/DecodeParms", img_up)
        self.assertEqual(img_up["/DecodeParms"]["/Predictor"], 12)
        self.assertEqual(img_up["/DecodeParms"]["/Colors"], 3)
        self.assertEqual(img_up["/DecodeParms"]["/Columns"], w)
        self.assertEqual(_decode_image_pixels(img_up), grad_rgb)

        img_raw = xobjs["/ImRaw"]
        self.assertEqual(img_raw["/ColorSpace"][0], "/ICCBased")
        self.assertNotIn("/DecodeParms", img_raw)
        self.assertEqual(_decode_image_pixels(img_raw), raw_pref_bytes)

    def test_smask_reference_preserved_and_smask_target_stays_device_gray(self):
        """Main image preserves /SMask IndirectObject; /SMask target stays /DeviceGray and never /Indexed."""
        writer = PdfWriter()
        icc_ref = _add_icc_profile(writer, 3, b"sRGB-smask-test" + b"\x02" * 521)

        h, w = 96, 96
        # Soft mask (smooth vertical alpha gradient in /DeviceGray) -> compresses well with Predictor 12.
        yy = np.arange(h, dtype=np.uint8)[:, None]
        xx = np.arange(w, dtype=np.uint8)[None, :]
        alpha = ((yy * 2 + xx // 3) & 0xFF).astype(np.uint8)
        raw_alpha = alpha.tobytes()
        smask_ref = _add_flate_image(writer, w, h, raw_alpha, NameObject("/DeviceGray"), compress_level=6)

        # Main RGB image with <=256 colors referencing smask_ref.
        rng = np.random.default_rng(123)
        pal = rng.integers(0, 256, size=(32, 3), dtype=np.uint8)
        idx = rng.integers(0, 32, size=(h, w), dtype=np.uint8)
        raw_rgb = pal[idx].tobytes()
        main_ref = _add_flate_image(
            writer,
            w,
            h,
            raw_rgb,
            ArrayObject([NameObject("/ICCBased"), icc_ref]),
            compress_level=6,
            extra_entries={"/SMask": smask_ref},
        )
        _attach_images_to_page(writer, {"/ImMain": main_ref})

        updated, saved = recompress_pdf_images_losslessly(writer)
        self.assertEqual(updated, 2)
        self.assertGreater(saved, 0)

        # Verify in-writer indirect reference preservation.
        new_main = writer._objects[main_ref.idnum - 1]
        self.assertIsInstance(new_main.raw_get("/SMask"), IndirectObject)
        self.assertEqual(new_main.raw_get("/SMask").idnum, smask_ref.idnum)

        reader = _roundtrip_reader(writer)
        img_main = reader.pages[0]["/Resources"]["/XObject"]["/ImMain"]
        self.assertEqual(img_main["/ColorSpace"][0], "/Indexed")
        self.assertIn("/SMask", img_main)
        self.assertIsInstance(img_main.raw_get("/SMask"), IndirectObject)
        smask_obj = img_main["/SMask"]
        self.assertEqual(smask_obj["/ColorSpace"], "/DeviceGray")
        self.assertEqual(_decode_image_pixels(img_main), raw_rgb)
        self.assertEqual(_decode_image_pixels(smask_obj), raw_alpha)

    def test_decode_or_color_key_mask_blocks_indexed_conversion(self):
        """<=256-color RGB images with /Decode or color-key /Mask must not convert to /Indexed."""
        writer = PdfWriter()
        h, w = 96, 96
        rng = np.random.default_rng(99)
        pal = rng.integers(0, 256, size=(16, 3), dtype=np.uint8)
        # Repeat horizontal patterns vertically so PNG Up still saves bytes even without /Indexed.
        row = pal[rng.integers(0, 16, size=w)]
        rgb = np.tile(row[None, :, :], (h, 1, 1))
        # Vary a few rows slightly while keeping <=256 colors and strong vertical correlation.
        rgb[48:, :, :] = pal[(np.arange(w) % 16)][None, :, :]
        raw_rgb = rgb.tobytes()

        decode_arr = ArrayObject([NumberObject(1), NumberObject(0), NumberObject(1),
                                  NumberObject(0), NumberObject(1), NumberObject(0)])
        mask_arr = ArrayObject([NumberObject(0), NumberObject(0), NumberObject(0),
                                NumberObject(0), NumberObject(0), NumberObject(0)])

        im_decode = _add_flate_image(
            writer, w, h, raw_rgb, NameObject("/DeviceRGB"), compress_level=1,
            extra_entries={"/Decode": decode_arr},
        )
        im_mask = _add_flate_image(
            writer, w, h, raw_rgb, NameObject("/DeviceRGB"), compress_level=1,
            extra_entries={"/Mask": mask_arr},
        )
        _attach_images_to_page(writer, {"/ImDecode": im_decode, "/ImMask": im_mask})

        recompress_pdf_images_losslessly(writer)

        reader = _roundtrip_reader(writer)
        xobjs = reader.pages[0]["/Resources"]["/XObject"]
        for name, key in (("/ImDecode", "/Decode"), ("/ImMask", "/Mask")):
            img = xobjs[name]
            self.assertEqual(img["/ColorSpace"], "/DeviceRGB")
            self.assertIn(key, img)
            self.assertEqual(_decode_image_pixels(img), raw_rgb)

    def test_icc_n1_processed_and_icc_n4_skipped_safely(self):
        """[/ICCBased] /N=1 is losslessly recompressed; /N=4 (CMYK) is skipped untouched."""
        writer = PdfWriter()
        icc_gray_ref = _add_icc_profile(writer, 1, b"Gray-ICC-profile" + b"\x03" * 200)
        icc_cmyk_ref = _add_icc_profile(writer, 4, b"CMYK-ICC-profile" + b"\x04" * 200)

        h, w = 128, 128
        yy, xx = np.meshgrid(np.arange(h, dtype=np.uint8), np.arange(w, dtype=np.uint8), indexing="ij")
        gray_raw = ((yy * 2 + xx) & 0xFF).astype(np.uint8).tobytes()
        cmyk_raw = np.stack([yy, xx, (yy + xx) & 0xFF, (yy ^ xx) & 0xFF], axis=-1).tobytes()

        im_gray = _add_flate_image(
            writer, w, h, gray_raw, ArrayObject([NameObject("/ICCBased"), icc_gray_ref]), compress_level=6
        )
        im_cmyk = _add_flate_image(
            writer, w, h, cmyk_raw, ArrayObject([NameObject("/ICCBased"), icc_cmyk_ref]), compress_level=1
        )
        orig_cmyk_data = writer._objects[im_cmyk.idnum - 1]._data
        _attach_images_to_page(writer, {"/ImGray": im_gray, "/ImCmyk": im_cmyk})

        updated, saved = recompress_pdf_images_losslessly(writer)
        self.assertEqual(updated, 1)
        self.assertGreater(saved, 0)
        self.assertEqual(writer._objects[im_cmyk.idnum - 1]._data, orig_cmyk_data)

        reader = _roundtrip_reader(writer)
        xobjs = reader.pages[0]["/Resources"]["/XObject"]

        img_gray = xobjs["/ImGray"]
        self.assertEqual(img_gray["/ColorSpace"][0], "/ICCBased")
        self.assertEqual(img_gray["/ColorSpace"][1].get_object()["/N"], 1)
        self.assertEqual(img_gray["/DecodeParms"]["/Colors"], 1)
        self.assertEqual(_decode_image_pixels(img_gray), gray_raw)

        img_cmyk = xobjs["/ImCmyk"]
        self.assertEqual(img_cmyk["/ColorSpace"][0], "/ICCBased")
        self.assertEqual(img_cmyk["/ColorSpace"][1].get_object()["/N"], 4)
        self.assertNotIn("/DecodeParms", img_cmyk)
        self.assertEqual(_decode_image_pixels(img_cmyk), cmyk_raw)

    def test_duplicate_icc_streams_are_deduplicated_by_sha256(self):
        """Identical ICCBased stream payloads reuse a single IndirectObject; distinct payloads remain separate."""
        writer = PdfWriter()
        srgb_payload = b"sRGB-IEC61966-2.1-" + bytes(range(256)) + bytes(range(255, -1, -1)) + b"012345"
        other_payload = b"Display-P3-profile" + bytes(range(256)) + bytes(range(255, -1, -1)) + b"6789ab"
        self.assertEqual(len(srgb_payload), 536)

        icc_ref_1 = _add_icc_profile(writer, 3, srgb_payload)
        icc_ref_2 = _add_icc_profile(writer, 3, srgb_payload)
        icc_ref_3 = _add_icc_profile(writer, 3, srgb_payload)
        icc_ref_other = _add_icc_profile(writer, 3, other_payload)
        self.assertNotEqual(icc_ref_1.idnum, icc_ref_2.idnum)
        self.assertNotEqual(icc_ref_1.idnum, icc_ref_3.idnum)

        # Image 1: <=256 colors (will become /Indexed with [/ICCBased, icc_ref_1])
        rng = np.random.default_rng(5)
        pal = rng.integers(0, 256, size=(20, 3), dtype=np.uint8)
        raw_pal = pal[rng.integers(0, 20, size=(80, 80))].tobytes()
        im1 = _add_flate_image(writer, 80, 80, raw_pal, ArrayObject([NameObject("/ICCBased"), icc_ref_1]))

        # Image 2: >256 colors (stays [/ICCBased, icc_ref_1])
        yy, xx = np.meshgrid(np.arange(80, dtype=np.uint8), np.arange(80, dtype=np.uint8), indexing="ij")
        raw_tc = np.stack([(yy * 3) & 0xFF, (xx * 3) & 0xFF, (yy ^ xx) & 0xFF], axis=-1).tobytes()
        im2 = _add_flate_image(writer, 80, 80, raw_tc, ArrayObject([NameObject("/ICCBased"), icc_ref_2]))

        # Image 3: tiny image that does not save >64B, but must still deduplicate its ICC ref!
        raw_tiny = bytes([10, 20, 30]) * 16
        im3 = _add_flate_image(writer, 4, 4, raw_tiny, ArrayObject([NameObject("/ICCBased"), icc_ref_3]),
                               compress_level=9)

        # Image 4: distinct ICC payload -> must NOT merge with icc_ref_1.
        im4 = _add_flate_image(writer, 4, 4, raw_tiny, ArrayObject([NameObject("/ICCBased"), icc_ref_other]),
                               compress_level=9)

        _attach_images_to_page(writer, {"/Im1": im1, "/Im2": im2, "/Im3": im3, "/Im4": im4})

        recompress_pdf_images_losslessly(writer)

        def _extract_icc_ref(obj):
            cs = obj.raw_get("/ColorSpace")
            if isinstance(cs, IndirectObject):
                cs = cs.get_object()
            if cs[0] == "/Indexed":
                cs = cs[1]
                if isinstance(cs, IndirectObject):
                    cs = cs.get_object()
            self.assertEqual(cs[0], "/ICCBased")
            return cs[1]

        ref1 = _extract_icc_ref(writer._objects[im1.idnum - 1])
        ref2 = _extract_icc_ref(writer._objects[im2.idnum - 1])
        ref3 = _extract_icc_ref(writer._objects[im3.idnum - 1])
        ref4 = _extract_icc_ref(writer._objects[im4.idnum - 1])

        self.assertEqual(ref1.idnum, icc_ref_1.idnum)
        self.assertEqual(ref2.idnum, icc_ref_1.idnum)
        self.assertEqual(ref3.idnum, icc_ref_1.idnum)
        self.assertNotEqual(ref4.idnum, icc_ref_1.idnum)

        # Round-trip through write_pdf_with_object_streams as well (which prunes unreferenced ICC streams).
        reader = _roundtrip_reader(writer, use_object_streams=True)
        xobjs = reader.pages[0]["/Resources"]["/XObject"]
        r1 = _extract_icc_ref(xobjs["/Im1"])
        r2 = _extract_icc_ref(xobjs["/Im2"])
        r3 = _extract_icc_ref(xobjs["/Im3"])
        r4 = _extract_icc_ref(xobjs["/Im4"])
        self.assertEqual(r1.idnum, r2.idnum)
        self.assertEqual(r1.idnum, r3.idnum)
        self.assertNotEqual(r1.idnum, r4.idnum)
        self.assertEqual(r1.get_object().get_data(), srgb_payload)
        self.assertEqual(r4.get_object().get_data(), other_payload)
        self.assertEqual(_decode_image_pixels(xobjs["/Im1"]), raw_pal)
        self.assertEqual(_decode_image_pixels(xobjs["/Im2"]), raw_tc)
        self.assertEqual(_decode_image_pixels(xobjs["/Im3"]), raw_tiny)

    def test_safety_gates_skip_image_mask_decode_parms_and_smask_in_data(self):
        """ImageMask=True, existing /DecodeParms, and /SMaskInData images are never modified."""
        writer = PdfWriter()
        h, w = 64, 64
        raw = bytes([128, 64, 32]) * (h * w)

        im_mask = _add_flate_image(
            writer, w, h, bytes([255]) * (h * w), NameObject("/DeviceGray"),
            compress_level=1, extra_entries={"/ImageMask": BooleanObject(True)},
        )
        im_dp = _add_flate_image(
            writer, w, h, raw, NameObject("/DeviceRGB"),
            compress_level=1,
            extra_entries={"/DecodeParms": DictionaryObject({NameObject("/Predictor"): NumberObject(1)})},
        )
        im_sid = _add_flate_image(
            writer, w, h, raw, NameObject("/DeviceRGB"),
            compress_level=1, extra_entries={"/SMaskInData": NumberObject(1)},
        )
        orig_blobs = [writer._objects[ref.idnum - 1]._data for ref in (im_mask, im_dp, im_sid)]
        _attach_images_to_page(writer, {"/ImMask": im_mask, "/ImDP": im_dp, "/ImSID": im_sid})

        updated, saved = recompress_pdf_images_losslessly(writer)
        self.assertEqual(updated, 0)
        self.assertEqual(saved, 0)
        for ref, blob in zip((im_mask, im_dp, im_sid), orig_blobs):
            self.assertEqual(writer._objects[ref.idnum - 1]._data, blob)


if __name__ == "__main__":
    unittest.main()
