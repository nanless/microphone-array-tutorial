"""Independent answers for E10-18..28 and read-only PCM contract failures."""
import math
import json
import shutil
import struct
import tempfile
import wave
from fractions import Fraction
from pathlib import Path
import unittest
import numpy as np
from codes.chapters.ch10.chapter10_experiments import (
    run_experiments, agc_anchor, noise_mismatch_anchor, channel_selection_anchor, ROOT,
)
from codes.chapters.ch10.core.noise_mismatch import build_fixture
from codes.chapters.ch10.core.pdm_and_eval import cic_decimation_metrics, p340_and_p808_evaluation
from codes.chapters.ch10.examples.generate_noise_mismatch import OUTPUT as NOISE_OUTPUT
from codes.chapters.ch00.core.audio_samples import agc_blocks_case, prepare_exports, read_pcm16


class Chapter10ExperimentsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.answers = run_experiments()

    def test_identifiers(self):
        self.assertEqual(list(self.answers), [f'E10-{i:02d}' for i in range(18, 29)])

    def test_subtraction_expectation_then_clipping(self):
        x = self.answers['E10-18']
        self.assertEqual(x['unclipped_power'], [3., -1.])
        self.assertEqual(x['mean_cross_term'], 0)
        self.assertAlmostEqual(x['clipped_mean'], 1.5)

    def test_alias_is_indistinguishable_at_output_samples(self):
        x = self.answers['E10-19']
        np.testing.assert_allclose(x['output'], [1, 0, -1, 0, 1, 0, -1, 0, 1], atol=1e-14)
        self.assertFalse(x['anti_alias_filter_run'])

    def test_agc_independent_block_recurrence_and_pcm(self):
        case = agc_blocks_case()
        files, groups = prepare_exports({'agc_blocks': case})
        source = case['signals']['agc_blocks_input'][0]
        for name, hop, alpha_hop in [('10ms', 160, 160), ('100ms', 1600, 1600), ('100ms_wrong_alpha', 1600, 160)]:
            gain = 1.
            expected = np.empty(32000)
            for start in range(0, 32000, hop):
                peak = max(abs(source[start:start+hop]))
                desired = min(8., .8/peak)
                tau = .02 if desired < gain else .2
                retention = math.exp(-alpha_hop/16000/tau)
                gain = min(retention*gain + (1-retention)*desired, 1/peak, 8.)
                expected[start:start+hop] = source[start:start+hop] * gain
            np.testing.assert_allclose(case['signals']['agc_blocks_'+name][0], expected, atol=2e-15)
            sample_rate, pcm = read_pcm16(files['agc_blocks_'+name+'.wav'][0])
            self.assertEqual((sample_rate, pcm.shape), (16000, (1, 32000)))
            np.testing.assert_array_equal(pcm[0], np.rint(expected*.7*32768)/32768)
            _, reference = read_pcm16(files['agc_blocks_input.wav'][0])
            for window, (start, stop) in case['parameters']['score_windows_samples_half_open'].items():
                ratio = np.linalg.norm(pcm[0, start:stop]) / np.linalg.norm(reference[0, start:stop])
                self.assertAlmostEqual(case['pcm_analysis']['agc_blocks_'+name]['windows'][window]['rms_ratio'], ratio)
        self.assertEqual(groups['agc_blocks']['common_export_gain'], .7)

    def test_agc_block_time_and_preburst_difference(self):
        x = self.answers['E10-20']
        self.assertEqual(x['availability']['10ms']['first_block_end_s'], .01)
        self.assertEqual(x['availability']['100ms']['first_block_end_s'], .1)
        a = x['float_analysis']
        self.assertAlmostEqual(a['agc_blocks_10ms']['windows']['before_burst']['rms_ratio'], 7.4667685408814)
        self.assertAlmostEqual(a['agc_blocks_100ms']['windows']['before_burst']['rms_ratio'], .93293158806913)

    def test_agc_published_integer_energy_independent(self):
        answer = self.answers['E10-20']
        self.assertTrue(answer['pcm_validation']['scored_from_stored_integer_pcm'])
        root = ROOT / 'codes/chapters/ch10/audio'
        def integers(stem):
            with wave.open(str(root/(stem+'.wav')), 'rb') as reader:
                return struct.unpack('<32000h', reader.readframes(32000))
        reference = integers('agc_blocks_input')
        for stem, score in answer['pcm_analysis'].items():
            samples = integers(stem)
            for key, (start, stop) in answer['parameters']['score_windows_samples_half_open'].items():
                denominator = sum(int(v)**2 for v in reference[start:stop])
                numerator = sum(int(v)**2 for v in samples[start:stop])
                self.assertEqual(score['windows'][key]['input_integer_squared_sum'], denominator)
                self.assertEqual(score['windows'][key]['output_integer_squared_sum'], numerator)
                self.assertAlmostEqual(score['windows'][key]['rms_ratio'], math.sqrt(numerator/denominator))

    def _temporary_agc_tree(self, directory):
        destination = Path(directory)
        manifest = destination / 'ch00/audio/MANIFEST.json'
        manifest.parent.mkdir(parents=True)
        shutil.copyfile(ROOT/'codes/chapters/ch00/audio/MANIFEST.json', manifest)
        audio = destination / 'ch10/audio'
        audio.mkdir(parents=True)
        for path in (ROOT/'codes/chapters/ch10/audio').glob('agc_blocks*.wav'):
            shutil.copyfile(path, audio/path.name)
        return destination, manifest

    def test_agc_corrupt_file_rejected_without_repair(self):
        with tempfile.TemporaryDirectory() as directory:
            root, _ = self._temporary_agc_tree(directory)
            self.assertTrue(agc_anchor(root)['pcm_validation']['checked_read_only'])
            path = root/'ch10/audio/agc_blocks_10ms.wav'
            corrupted = path.read_bytes()[:-2]+b'\x01\x00'
            path.write_bytes(corrupted)
            with self.assertRaises(ValueError):
                agc_anchor(root)
            self.assertEqual(path.read_bytes(), corrupted)

    def test_agc_stale_nan_bool_and_duplicate_manifest_rejected(self):
        for mutation in ('source', 'nan', 'bool', 'duplicate'):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as directory:
                root, path = self._temporary_agc_tree(directory)
                manifest = json.loads(path.read_text())
                if mutation == 'source':
                    manifest['generator_inputs'][next(iter(manifest['generator_inputs']))] = '0'*64
                elif mutation == 'nan':
                    manifest['groups']['agc_blocks']['common_export_gain'] = float('nan')
                elif mutation == 'bool':
                    next(r for r in manifest['files'] if r['group'] == 'agc_blocks')['channels'] = True
                blob = json.dumps(manifest)
                if mutation == 'duplicate':
                    blob = '{"schema_version": 2,'+blob[1:]
                path.write_text(blob)
                with self.assertRaises(ValueError):
                    agc_anchor(root)
                self.assertEqual(path.read_text(), blob)

    def test_soft_noise_update_exact_fractions(self):
        rows = self.answers['E10-21']['rows']
        p, noise = Fraction(0), Fraction(1)
        for row, indicator, expected in zip(rows, (1, 1, 0),
                                            (Fraction(9, 5), Fraction(54, 25), Fraction(603, 200))):
            p = (p+indicator)/2
            # Average the H1 hold and H0 recursive update directly, rather
            # than reproducing the implementation's combined retention.
            noise = p*noise+(1-p)*(Fraction(4, 5)*noise+Fraction(9, 5))
            self.assertEqual(noise, expected)
            self.assertEqual(Fraction(row['noise_power_fraction']), noise)
        self.assertFalse(self.answers['E10-21']['complete_mcra_run'])

    def test_finite_tail_independent_reverse_sum(self):
        x = self.answers['E10-22']
        squared = [Fraction(1), Fraction(1, 2), Fraction(1, 4), Fraction(1, 8)]
        running, reverse = Fraction(0), []
        for value in reversed(squared):
            running += value
            reverse.insert(0, running)
        self.assertEqual([Fraction(v) for v in x['retained_tail_energy_fractions']], reverse)
        full_slope = 10*math.log10(.5)/.1
        self.assertAlmostEqual(x['infinite_tail_t60_s'], -60/full_slope)
        finite_slope = 10*math.log10(float(reverse[-1]/reverse[0]))/.3
        self.assertAlmostEqual(x['finite_endpoint_extrapolated_t60_s'], -60/finite_slope)
        self.assertLess(x['finite_endpoint_extrapolated_t60_s'], x['infinite_tail_t60_s'])
        self.assertFalse(x['rt20_measurement'])

    def test_nonpreemptive_timeline_and_bound_are_distinct(self):
        x = self.answers['E10-23']
        job = x['nonpreemptive']
        self.assertEqual(job['B_start_ms']+x['tasks']['B']['service_ms'], job['A_start_ms'])
        self.assertEqual(job['A_finish_ms']-job['A_release_ms'], 16)
        self.assertGreater(job['response_ms'], x['tasks']['A']['deadline_ms'])
        self.assertEqual(x['response_upper_bound_ms'], 17)

    def test_external_clock_ambiguity_exact_and_common_scale_cancellation(self):
        x = self.answers['E10-24']
        device2 = Fraction(100020001, 100000000)
        timer2 = Fraction(10001, 10000)
        self.assertEqual(device2/timer2, Fraction(10001, 10000))
        self.assertEqual([r['observed_rate_ratio_fraction'] for r in x['scenarios']], ['10001/10000']*2)
        self.assertEqual(x['timestamp_slope_fraction'], '1/10001')
        for timer in (Fraction(1), Fraction(17, 13)):
            self.assertEqual((device2/timer)/(timer2/timer), device2/timer2)

    def test_noise_expected_power_integrates_entire_window(self):
        fixture = build_fixture()
        centers = fixture['spectral']['frame_centers_samples']
        power = fixture['spectral']['known_variance_power']
        self.assertAlmostEqual(power[list(centers).index(10000//128*128)], .1728)
        self.assertAlmostEqual(power[list(centers).index(23040)], 2.7648)
        # Independent trigonometric window, with variance changed at the
        # middle sample; no call to periodic_hann or the spectrum kernel.
        total = sum((.03**2 if i < 256 else .12**2)
                    *(.5-.5*math.cos(2*math.pi*i/512))**2 for i in range(512))
        self.assertAlmostEqual(total, 1.47555)
        self.assertAlmostEqual(power[list(centers).index(19200)], total)

    def test_noise_conditioned_components_keep_finite_cross_term(self):
        fixture = build_fixture()
        answer = self.answers['E10-25']
        for window, (start, stop) in fixture['parameters']['score_windows'].items():
            reference = fixture['signals']['noise_reference'][0, start:stop]
            for stem, parts in fixture['components'].items():
                distortion = parts['target'][0, start:stop]-reference
                residual = parts['noise'][0, start:stop]
                mse = sum(float(d+n)**2 for d, n in zip(distortion, residual))/(stop-start)
                measured = answer['floating_point']['score_windows'][window]['scores'][stem+'.wav']
                self.assertAlmostEqual(mse, measured['mse'], places=14)
                cross = 2*sum(float(d)*float(n) for d, n in zip(distortion, residual))/(stop-start)
                self.assertAlmostEqual(cross, measured['twice_cross_term'], places=14)
        self.assertLess(answer['floating_point']['score_windows']['before_step']['scores']
                        ['noise_polluted.wav']['twice_cross_term'], 0)

    def test_noise_published_pcm_integer_scores(self):
        answer = self.answers['E10-25']
        self.assertTrue(answer['pcm_validation']['scored_from_stored_integer_pcm'])
        integers = {}
        for path in NOISE_OUTPUT.glob('*.wav'):
            with wave.open(str(path), 'rb') as reader:
                self.assertEqual((reader.getframerate(), reader.getnchannels(), reader.getnframes()),
                                 (16000, 1, 32000))
                integers[path.name] = struct.unpack('<32000h', reader.readframes(32000))
        for window, (start, stop) in answer['parameters']['score_windows'].items():
            measured = answer['pcm_analysis']['score_windows'][window]
            reference = integers['noise_reference.wav'][start:stop]
            denominator = sum(v*v for v in reference)
            self.assertEqual(denominator, 71466999200)
            self.assertEqual(measured['reference_squared_sum_pcm_integer'], denominator)
            for filename, row in measured['scores'].items():
                numerator = sum((v-r)**2 for v, r in zip(integers[filename][start:stop], reference))
                self.assertEqual(row['error_squared_sum_pcm_integer'], numerator)
                self.assertEqual(row['mse'], numerator/((stop-start)*32768**2))
                self.assertEqual(row['nmse'], numerator/denominator)

    def test_noise_missing_assets_are_not_generated(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory)/'not-generated'
            with self.assertRaises(ValueError):
                noise_mismatch_anchor(missing)
            self.assertFalse(missing.exists())

    def test_noise_corrupt_pcm_is_not_repaired(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)/'assets'
            shutil.copytree(NOISE_OUTPUT, destination)
            self.assertTrue(noise_mismatch_anchor(destination)['pcm_validation']['checked_read_only'])
            path = destination/'noise_fixed.wav'
            changed = bytearray(path.read_bytes())
            changed[44+2*10000] ^= 1
            path.write_bytes(changed)
            with self.assertRaises(ValueError):
                noise_mismatch_anchor(destination)
            self.assertEqual(path.read_bytes(), changed)

    def test_channel_selection_separates_target_loss_and_noise(self):
        answer = self.answers['E10-26']
        controls = answer['mathematical_control']['controls']
        self.assertEqual(controls['stale']['target_response_real_imag'], [0, 0])
        self.assertEqual(controls['stale']['normalized_noise_power'], .5)
        self.assertAlmostEqual(controls['recomputed']['target_response_real_imag'][0], 1)
        self.assertAlmostEqual(controls['recomputed']['normalized_noise_power'], 1.5)
        self.assertTrue(answer['pcm_validation']['checked_read_only'])
        self.assertTrue(answer['pcm_validation']['scored_from_stored_integer_pcm'])
        measured = answer['pcm_analysis']
        self.assertEqual(measured['reference_squared_sum_pcm_integer'], 146027417700)
        self.assertEqual(measured['mse_integer_denominator'], 29205777612800)
        for role, error in [('healthy_output', 73014637900), ('stale_output', 219018750300),
                            ('recomputed_output', 219050854800)]:
            row = measured['scores'][role]
            self.assertEqual(row['error_squared_sum_pcm_integer'], error)
            self.assertEqual(row['mse'], error/29205777612800)
            self.assertEqual(row['nmse'], error/146027417700)

    def test_channel_missing_assets_are_not_generated(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory)/'not-generated'
            with self.assertRaises(ValueError):
                channel_selection_anchor(missing)
            self.assertFalse(missing.exists())

    def test_channel_corrupt_pcm_is_not_repaired(self):
        from codes.chapters.ch10.examples.generate_channel_audio import DEFAULT_OUTPUT
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)/'assets'
            shutil.copytree(DEFAULT_OUTPUT, destination)
            path = destination/'channel_stale_output.wav'
            changed = bytearray(path.read_bytes())
            changed[44+2*10000] ^= 1
            path.write_bytes(changed)
            before = {p.name: (p.read_bytes(), p.stat().st_mtime_ns)
                      for p in destination.iterdir()}
            with self.assertRaises(ValueError):
                channel_selection_anchor(destination)
            self.assertEqual(before, {p.name: (p.read_bytes(), p.stat().st_mtime_ns)
                                     for p in destination.iterdir()})

    def test_pdm_cic_register_droop_and_half_clock_skew_independent(self):
        ans = self.answers['E10-27']
        r16 = ans['stage1_R16']
        r64 = ans['stage1_R64']
        r64_16k = ans['single_16khz_R64_7khz']
        # Independent moving-average DFT sum for 16-tap and 64-tap boxcars.
        omega_pdm = 2 * math.pi * 7000 / 3_072_000
        box16 = abs(sum(np.exp(-1j * omega_pdm * k) for k in range(16)) / 16)
        box64 = abs(sum(np.exp(-1j * omega_pdm * k) for k in range(64)) / 64)
        # Bipolar signed two's-complement {-1, +1} (B_in=2) vs unipolar unsigned {0, 1} (B_in=1):
        # 17-bit signed max is 2**16 - 1 = 65535 < 65536 (overflows at all +1); needs 18-bit signed (6-bit headroom in 24-bit).
        # 25-bit signed max is 2**24 - 1 = 16777215 < 16777216 (overflows at all +1); needs 26-bit signed.
        self.assertLess((1 << 16) - 1, 16**4)
        self.assertGreaterEqual((1 << 17) - 1, 16**4)
        self.assertLess((1 << 24) - 1, 64**4)
        self.assertGreaterEqual((1 << 25) - 1, 64**4)
        self.assertEqual(
            (r16['dc_gain'], r16['unipolar_unsigned_bits'], r16['bipolar_signed_bits'],
             r16['max_register_bits'], r16['signed_24bit_headroom_bits'],
             r16['fits_unsigned_24bit'], r16['fits_signed_24bit']),
            (65536, 17, 18, 18, 6, True, True),
        )
        self.assertEqual(
            (r64['dc_gain'], r64['unipolar_unsigned_bits'], r64['bipolar_signed_bits'],
             r64['max_register_bits'], r64['signed_24bit_headroom_bits'],
             r64['fits_unsigned_24bit'], r64['fits_signed_24bit']),
            (16777216, 25, 26, 26, -2, False, False),
        )
        # Explicit unipolar unsigned call (input_bits=1) still reports unsigned 17/25 and bipolar signed 18/26.
        r16_unipolar = cic_decimation_metrics(3_072_000.0, 16, 4, 7000.0, input_bits=1)
        self.assertEqual((r16_unipolar['max_register_bits'], r16_unipolar['bipolar_signed_bits']), (17, 18))
        r64_unipolar = cic_decimation_metrics(3_072_000.0, 64, 4, 7000.0, input_bits=1)
        self.assertEqual((r64_unipolar['max_register_bits'], r64_unipolar['bipolar_signed_bits']), (25, 26))

        self.assertAlmostEqual(r16['passband_gain'], box16**4, places=12)
        self.assertAlmostEqual(r16['passband_droop_db'], 80 * math.log10(box16), places=11)
        self.assertAlmostEqual(r64['passband_droop_db'], 80 * math.log10(box64), places=11)
        self.assertAlmostEqual(r16['group_delay_us'], float(Fraction(4 * 15 * 1_000_000, 6_144_000)), places=12)
        self.assertAlmostEqual(r64['group_delay_us'], float(Fraction(4 * 63 * 1_000_000, 6_144_000)), places=12)
        # Independent check of 16 kHz single-stage R=64 droop at 7 kHz (-11.7216 dB vs continuous -11.7243 dB).
        exact_16k_stage = math.sin(7 * math.pi / 16) / (64 * math.sin(7 * math.pi / 1024))
        self.assertAlmostEqual(r64_16k['passband_droop_db'], 80 * math.log10(exact_16k_stage), places=11)
        self.assertAlmostEqual(r64_16k['continuous_sinc_droop_db'],
                               80 * math.log10(math.sin(7 * math.pi / 16) / (7 * math.pi / 16)), places=11)
        # Independent stereo half-clock skew and 2-mic cardioid null shift.
        self.assertAlmostEqual(ans['half_clock_skew_ns'], 1e9 / 6_144_000, places=9)
        self.assertAlmostEqual(ans['phase_error_7khz_deg'], float(Fraction(105, 256)), places=12)
        expected_null = math.degrees(math.acos(-(1 - (343 / 6_144_000) / 0.012)))
        self.assertAlmostEqual(ans['endfire_null_deg'], expected_null, places=12)
        self.assertAlmostEqual(ans['endfire_null_shift_deg'], 180 - expected_null, places=12)
        # Independent HAL (1.0, 0.8) 180-deg to 0-deg differential ratio at 1 kHz.
        two_omega_tau = 4 * math.pi * 1000 * 0.012 / 343
        expected_hal = 0.2 / math.sqrt(1 + 0.64 - 1.6 * math.cos(two_omega_tau))
        self.assertAlmostEqual(ans['hal_voice_comm_180_rel_linear'], expected_hal, places=12)
        for bad_kwargs in (
            dict(pdm_clock_hz=3_072_000.0, decimation=True, order=4, eval_freq_hz=7000.0),
            dict(pdm_clock_hz=3_072_000.0, decimation=64, order=4, eval_freq_hz=24000.0),
            dict(pdm_clock_hz=float('nan'), decimation=16, order=4, eval_freq_hz=7000.0),
        ):
            with self.assertRaises(ValueError):
                cic_decimation_metrics(**bad_kwargs)

    def test_cic_exact_inband_null_and_adjacent_frequencies(self):
        # RM = 128; 24 kHz is exactly one cycle across the 128 taps.
        f_clock, notch = 3_072_000, 24_000.0
        exact = cic_decimation_metrics(f_clock, 32, 2, notch, diff_delay=4)
        self.assertEqual(exact['passband_gain'], 0.0)
        self.assertIsNone(exact['passband_droop_db'])
        self.assertIsNone(exact['continuous_sinc_droop_db'])
        for nearby in (math.nextafter(notch, 0), math.nextafter(notch, math.inf)):
            side = cic_decimation_metrics(f_clock, 32, 2, nearby, diff_delay=4)
            self.assertGreater(side['passband_gain'], 0.0)
            self.assertTrue(math.isfinite(side['passband_droop_db']))

    def test_acr_votes_and_anchor_means_have_different_domains(self):
        votes = dict(worker_id='w', trap=1, gold=[5, 1], clips=[3, 4])
        inputs = ((0.2, 0.2), {'C': (0.16, 0.18)})
        result = p340_and_p808_evaluation(*inputs, [votes], gold_targets=(4.8, 1.4))
        self.assertEqual(result['p808']['screened_mos'], 3.5)
        for invalid in (dict(votes, gold=[4.5, 1]), dict(votes, clips=[3.5, 4])):
            with self.assertRaises(ValueError):
                p340_and_p808_evaluation(*inputs, [invalid])
        for targets in ((6, 1), (5, 0)):
            with self.assertRaises(ValueError):
                p340_and_p808_evaluation(*inputs, [votes], gold_targets=targets)

    def test_p340_attenuation_is_finite_at_extreme_rms_ratios(self):
        # The second case would round the ratio down to one subnormal unit.
        cases = (
            (1e-308, 1e308, -12320.0),
            (math.ldexp(1.25, -1000), math.ldexp(1.0, 74),
             20.0 * (math.log10(1.25) - 1074 * math.log10(2.0))),
        )
        votes = [{"worker_id": "w", "trap": 1, "gold": (5, 1), "clips": [4]}]
        for low, high, expected in cases:
            with self.subTest(low=low, high=high):
                result = p340_and_p808_evaluation(
                    (low, high), {"candidate": (high, low)}, votes,
                )
                row = result["p340"]["candidate"]
                self.assertAlmostEqual(row["sending_dt_attenuation_db"], expected, places=10)
                self.assertAlmostEqual(row["receiving_dt_attenuation_db"], -expected, places=10)

    def test_p340_duplex_types_and_p808_exact_fraction_screening(self):
        ans = self.answers['E10-28']
        p340 = ans['p340']
        self.assertEqual([p340[k]['attenuation_type'] for k in ('A', 'B', 'C')],
                         ['Type 3', 'Type 2b', 'Type 1'])
        self.assertAlmostEqual(p340['A']['sending_dt_attenuation_db'], 20 * math.log10(5), places=12)
        self.assertAlmostEqual(p340['B']['sending_dt_attenuation_db'], 20 * math.log10(2.5), places=12)
        self.assertAlmostEqual(p340['B']['receiving_dt_attenuation_db'], 20 * math.log10(2), places=12)
        self.assertAlmostEqual(p340['C']['sending_dt_attenuation_db'], 20 * math.log10(1.25), places=12)
        self.assertAlmostEqual(p340['C']['receiving_dt_attenuation_db'], 20 * math.log10(10 / 9), places=12)
        for row in p340.values():
            self.assertIsNone(row['joint_type'])
            self.assertEqual(row['joint_status'], 'insufficient_evidence')
        p808 = ans['p808']
        self.assertEqual(p808['accepted_workers'], ['w1', 'w2', 'w3', 'w4'])
        self.assertEqual(p808['rejected_workers'], ['w5', 'w6'])
        self.assertEqual((p808['raw_mos_fraction'], p808['screened_mos_fraction'], p808['screening_difference_fraction']),
                         ('29/8', '69/16', '11/16'))
        self.assertEqual((p808['raw_mos'], p808['screened_mos'], p808['screening_difference']),
                         (3.625, 4.3125, 0.6875))
        self.assertEqual(p808['worker_retention_fraction'], '2/3')
        with self.assertRaises(ValueError):
            p340_and_p808_evaluation(
                (0.2, 0.2), {'C': (0.16, 0.18)},
                [{'worker_id': 'bad', 'trap': 3, 'gold': (3, 3), 'clips': [3, 3]}],
            )


if __name__ == '__main__':
    unittest.main()
