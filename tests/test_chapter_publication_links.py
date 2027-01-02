"""A chapter's GitHub anchor, website heading and PDF link must name the same section."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

from scripts import build_pdf, build_pdf_en, build_site, build_site_en, style_lint
from scripts.build_markdown_helpers import math_punctuation_issues, render_markdown, shield_math
from scripts.chapter_anchors import synchronized

ROOT = Path(__file__).resolve().parents[1]


class ChapterPublicationLinks(unittest.TestCase):
    def test_numbered_headings_anchor_all_three_readers(self):
        text = ('## Chapter\n\n### 4.2 GCC\n\n#### 4.2.1 Delay\n\n'
                '[Local](#sec-4-2-1)\n\n```md\n### 4.5 Code\n```\n')
        updated = synchronized(text)
        self.assertEqual(synchronized(updated), updated)
        self.assertEqual(updated.count('<a name="sec-4-2"></a>'), 1)
        self.assertEqual(updated.count('<a name="sec-4-2-1"></a>'), 1)
        self.assertNotIn('name="sec-4-5"', updated)
        self.assertEqual(render_markdown(text), render_markdown(updated))
        source = "04_doa-estimation.md"
        for folder, render, book in ((build_site.SRC, build_site.render, build_pdf.rewrite_repository_links),
                                     (build_site_en.SRC_EN, build_site_en.render_en, build_pdf_en.rewrite_repository_links_en)):
            file = folder / source
            html, _ = render(updated, file)
            self.assertEqual(html.count('id="sec-4-2-1"'), 1)
            self.assertNotIn('name="sec-4-2', html)
            self.assertIn('href="#ch-4-sec-4-2-1"', book('<a href="#sec-4-2-1">Local</a>', file))
            src = folder / "02_basics-signal-model.md"
            self.assertIn('href="#ch-4-sec-4-2"', book(f'<a href="{source}#sec-4-2">DOA</a>', src))

    def test_numbered_markers_are_updated_without_changing_code_examples(self):
        sample = '<a name="sec-4-2"></a>\n\n### 4.3 New\n\n~~~\n<a name="sec-4-9"></a>\n\n### 4.9 Fake\n~~~\n'
        self.assertEqual(synchronized(sample), sample.replace('name="sec-4-2"', 'name="sec-4-3"'))
        self.assertIn('name="sec-4-9"', render_markdown(sample).replace('&quot;', '"'))
        self.assertEqual(synchronized('### 4.2 Text\r\n'), '<a name="sec-4-2"></a>\r\n\r\n### 4.2 Text\r\n')

    @unittest.skipUnless(shutil.which("node"), "Node.js is required for the language link test")
    def test_language_switch_links_to_canonical_peer_fragments(self):
        chapter = "01_problem-definition.md"
        research = "03_industrial_deployment.md"
        source_reproduction = "04_source_reproduction.md"
        imaging = "12_acoustic-imaging.md"
        cases = [
            (build_site.SRC, build_site_en.SRC_EN, imaging,
             [("#damas-联合反演与-clean-sc-相干剥离直观对比", "#sec-u-dddb937e4d",
               "sec-u-f15d4331c5", "named"),
              ("#named-before-content", "", "sec-u-f15d4331c5", "not-heading"),
              ("#named-link", "", "sec-u-f15d4331c5", "has-href"),
              ("#sec-u-f15d4331c5", "#sec-u-dddb937e4d", "missing-id", "id-priority")]),
            (build_site_en.SRC_EN, build_site.SRC, imaging,
             [("#visual-comparison-damas-joint-inversion-versus-clean-sc-coherent-stripping",
               "#sec-u-f15d4331c5", "sec-u-dddb937e4d", "named")]),
            (build_site.SRC, build_site_en.SRC_EN, "04_doa-estimation.md",
             [("#%65q-4-12", "#eq-4-12"), ("#sec-8", "#sec-4-6", "sec-4-6"),
              ("#eq-4-99", ""), ("#%", ""), ("#main-content", "#main-content")]),
            (build_site.SRC, build_site_en.SRC_EN, chapter,
             [("#sec-u-5cd90bfd4e", "#sec-u-b6e1d46e8a")]),
            (build_site_en.SRC_EN, build_site.SRC, chapter,
             [("#sec-u-b6e1d46e8a", "#sec-u-5cd90bfd4e"), ("#sec-u-5cd90bfd4e", "")]),
            (build_site.SRC, build_site_en.SRC_EN, "15_target-extraction-diarization.md",
             [("#same-meetings-transcript-scoring", "#same-meetings-transcript-scoring"),
              ("#e17-03", "#e15-02", "e15-02")]),
            (build_site.RESEARCH_ROOT, build_site_en.RESEARCH_EN, research,
             [("#meeting-scoring-audit", "#meeting-scoring-audit")]),
            (build_site_en.RESEARCH_EN, build_site.RESEARCH_ROOT, research,
             [("#meeting-scoring-audit", "#meeting-scoring-audit")]),
            (build_site.RESEARCH_ROOT, build_site_en.RESEARCH_EN, source_reproduction,
             [("#appendix-solver-contracts", "#appendix-solver-contracts"),
              ("#appendix-b-reproduction", "#appendix-b-reproduction"),
              ("#tac-contracts", "#tac-contracts"), ("#main-content", "#main-content")]),
        ]
        pages = []
        for current, peer, name, fragments in cases:
            current_path = current / name
            md = current_path.read_text(encoding="utf-8")
            render = build_site.render if current in (build_site.SRC, build_site.RESEARCH_ROOT) else build_site_en.render_en
            body, _ = render(md, current_path)
            for fragment in fragments:
                if len(fragment) == 4 and fragment[3] == "named":
                    slug, _, canonical, _ = fragment
                    self.assertRegex(
                        body, rf'<p><a name="{re.escape(slug[1:])}"></a></p>\s*'
                              rf'(?:<span [^>]*class="anchor-alias" [^>]*></span>)*(?:<h[1-4] id="{canonical}">|<p>)'
                    )
            pages.append([build_site.paired_navigation_script(
                body, build_site.parse_headings(md), peer / name, equations=current.name.startswith("chapters")
            ), fragments])
        js = '''
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const origins = [['https:', 'example.org'], ['file:', ''], ['http:', '[::1]'], ['http:', '192.168.1.10']];
for (const [script, fragments] of JSON.parse(fs.readFileSync(0, 'utf8'))) {
    for (const [protocol, hostname] of origins) {
        const location = {protocol, hostname, hash: fragments[0][0]};
        const remote = 'https://example.org/peer.html', local = '../peer.html';
        const link = {
            href: remote, dataset: {langPeer: local},
            classList: {contains: name => name === 'lang-switch'},
        };
        let headerHeight = 95, clearance, observe, targetTop = 103, scrollCount = 0;
        const topbar = {getBoundingClientRect: () => ({height: headerHeight, bottom: headerHeight})};
        const targets = new Map();
        const namedTargets = new Map();
        const makeTarget = (id, alias, nextElementSibling = null, kind = 'heading') => ({
            id, nextElementSibling,
            classList: {contains: name => alias && name === 'anchor-alias'},
            matches: selector => (selector === 'a[name]:not([href])' && kind === 'named') ||
                (selector === 'h1[id],h2[id],h3[id],h4[id]' && kind === 'heading'),
            getBoundingClientRect: () => ({top: targetTop}),
            scrollIntoView: ({block}) => {
                assert.equal(block, 'start');
                ++scrollCount;
                targetTop = parseInt(clearance);
            },
        });
        for (const [hash, expected, canonical, kind] of fragments) {
            if (!expected && !kind) continue;
            const id = decodeURIComponent(hash.slice(1));
            const next = makeTarget(canonical, false, null, kind === 'not-heading' ? 'paragraph' : 'heading');
            if (kind) {
                const marker = makeTarget('', false, null, kind === 'has-href' ? 'link' : 'named');
                marker.parentElement = {
                    matches: selector => selector === 'p',
                    childElementCount: 1,
                    textContent: '',
                    nextElementSibling: makeTarget('legacy', true, next),
                };
                namedTargets.set(id, [marker]);
                if (kind === 'id-priority') targets.set(id, makeTarget(id, false));
            } else {
                targets.set(id, canonical
                    ? makeTarget(id, true, makeTarget('legacy', true, next))
                    : makeTarget(id, false));
            }
        }
        const document = {
            getElementById: id => targets.get(id) || null,
            getElementsByName: name => namedTargets.get(name) || [],
            querySelector: selector => selector === '.topbar' ? topbar : null,
            querySelectorAll: selector => selector === 'a[data-lang-peer]' ? [link] : [],
            documentElement: {clientWidth: 320, style: {setProperty: (name, value) => {
                assert.equal(name, '--site-anchor-clearance');
                clearance = value;
            }}},
        };
        class ResizeObserver {
            constructor(callback) { observe = callback; }
            observe(target) { assert.equal(target, topbar); }
        }
        const events = new Map();
        const window = {addEventListener: (event, listener) => {
            events.set(event, [...(events.get(event) || []), listener]);
        }};
        const dispatch = event => events.get(event).forEach(listener => listener());
        const history = {state: null, replaceState(state) { this.state = state; }};
        vm.runInNewContext(script, {document, navigator: {onLine: true}, location, window, ResizeObserver, history,
            getComputedStyle: () => ({scrollMarginTop: clearance})});
        const base = local;
        assert.equal(link.href, base + fragments[0][1]);
        assert.equal(clearance, '103px');

        dispatch('load');
        headerHeight = 47.25;
        observe();
        assert.equal(clearance, '56px');
        document.documentElement.clientWidth = 800;
        targetTop = 1500;
        dispatch('scroll');
        dispatch('resize');
        assert.equal(scrollCount, 1);
        assert.equal(targetTop, 56);
        targetTop = -300;
        dispatch('scroll');
        document.documentElement.clientWidth = 900;
        dispatch('resize');
        assert.equal(scrollCount, 1);

        for (const [hash, expected] of fragments.slice(1)) {
            location.hash = hash;
            dispatch('hashchange');
            assert.equal(link.href, base + expected);
        }
    }
}
'''
        subprocess.run(["node", "-e", js], input=json.dumps(pages), text=True, check=True)

    @unittest.skipUnless(shutil.which("node"), "Node.js is required for the file history test")
    def test_history_restores_offsets_only_for_the_exact_entry_and_width(self):
        js = '''
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const script = fs.readFileSync(0, 'utf8');
async function check(kind, supportsEntryKey, protocol = 'file:') {
    const frames = [];
    const gap = kind === 'alias' ? 0 : 78;
    const headingOffset = {named: 7, alias: 85}[kind] ?? 0;
    const anchorId = {figure: 'fig-99', exercise: 'e15-02'}[kind];
    let markerTop = gap, scrollCount = 0, offsetCorrections = 0, navigation = 'back_forward';
    const heading = {
        id: anchorId || 'canonical',
        classList: {contains: () => false},
        matches: selector => anchorId ? selector === 'a[id]:not([href])' : selector.includes('h3[id]'),
        getBoundingClientRect: () => ({top: markerTop + headingOffset}),
    };
    const canonical = kind === 'canonical' || Boolean(anchorId);
    const marker = canonical ? heading : {
        id: kind === 'alias' ? 'legacy' : '',
        matches: selector => kind === 'named' && selector === 'a[name]:not([href])',
        classList: {contains: name => kind === 'alias' && name === 'anchor-alias'},
        getBoundingClientRect: () => ({top: markerTop}),
        nextElementSibling: heading,
    };
    marker.scrollIntoView = ({block, inline}) => {
        assert.equal(block, 'start');
        assert.equal(inline, 'nearest');
        scrollCount++;
        markerTop = gap;
    };
    const fragment = canonical ? heading.id : 'legacy';
    const topbar = {getBoundingClientRect: () => ({height: 70, bottom: 70})};
    const history = {state: {existing: 'kept'}, replaceState(state) { this.state = state; }};
    const localFile = protocol === 'file:';
    const location = {protocol, hostname: localFile ? '' : '127.0.0.1', hash: '#' + fragment,
        href: (localFile ? 'file://' : 'http://127.0.0.1') + '/tutorial/chapter.html#' + fragment};
    const document = {
        getElementById: id => id === fragment && kind !== 'named' ? marker : null,
        getElementsByName: name => name === fragment && kind === 'named' ? [marker] : [],
        querySelector: selector => selector === '.topbar' ? topbar : null,
        querySelectorAll: () => [],
        documentElement: {clientWidth: 320, style: {setProperty() {}}},
    };
    const window = new EventTarget();
    window.scrollBy = (left, top) => {
        assert.equal(left, 0);
        markerTop -= top;
        offsetCorrections++;
    };
    const entry = {key: 'first-entry', url: location.href};
    const duplicate = {key: 'duplicate-entry', url: location.href};
    const destination = {key: 'destination', url: 'file:///tutorial/peer.html'};
    const stored = new Map();
    const storage = {
        getItem: key => stored.get(key) ?? null,
        setItem: (key, value) => stored.set(key, value),
    };
    if (supportsEntryKey) window.navigation = {currentEntry: entry};
    const context = {document, location, history, window, navigator: {onLine: true},
        AbortController, sessionStorage: storage,
        ResizeObserver: class { observe() {} },
        getComputedStyle: () => ({scrollMarginTop: gap + 'px'}),
        performance: {getEntriesByType: () => [{ type: navigation }]},
        requestAnimationFrame: callback => frames.push(callback)};
    vm.runInNewContext(script, context);

    const dispatch = (type, extra = {}) => window.dispatchEvent(Object.assign(new Event(type), extra));
    const finishLayout = async () => {
        await new Promise(setImmediate);
        while (frames.length) frames.shift()();
    };
    const show = async (persisted = false) => {
        dispatch('pageshow', {persisted});
        await finishLayout();
    };
    if (supportsEntryKey) {
        window.navigation.currentEntry = destination;
        dispatch('pagehide', {persisted: !localFile});
        assert.equal(stored.get('tutorial-heading:first-entry'), location.hash);
        assert.equal(stored.has('tutorial-heading:destination'), false);
    } else {
        dispatch('pagehide');
        assert.equal(history.state.siteHeadingAnchor, location.hash);
    }
    assert.equal(history.state.existing, 'kept');

    const firstState = history.state;
    history.state = null;
    if (supportsEntryKey) window.navigation.currentEntry = duplicate;
    markerTop = gap - 400;
    await show();
    assert.equal(scrollCount, 0);
    assert.equal(markerTop, gap - 400);
    history.state = firstState;
    if (supportsEntryKey) {
        assert.equal(stored.get('tutorial-heading:first-entry'), location.hash);
        window.navigation.currentEntry = entry;
    }
    markerTop = gap - 28;
    await show();
    assert.equal(scrollCount, 1);
    assert.equal(markerTop, gap);

    markerTop = gap - 400;
    if (!localFile) {
        await show(true);
        assert.equal(scrollCount, 1);
        assert.equal(markerTop, gap - 400);
    }
    await show(localFile);
    assert.equal(scrollCount, 2);
    assert.equal(markerTop, gap);

    // The same entry may be left again after a deliberate, even small scroll.
    markerTop = gap - 12;
    if (supportsEntryKey) {
        window.navigation.currentEntry = destination;
    } else {
        const outgoingState = history.state;
        const destinationState = {siteReadingEntry: 'destination', siteHeadingAnchor: '#other'};
        history.state = destinationState;
        dispatch('pagehide');
        assert.equal(history.state, destinationState);
        history.state = outgoingState;
    }
    dispatch('pagehide');
    let savedPosition;
    if (supportsEntryKey) {
        savedPosition = JSON.parse(stored.get('tutorial-heading:first-entry'));
        assert.equal(stored.has('tutorial-heading:destination'), false);
        window.navigation.currentEntry = entry;
        history.state = {siteHeadingAnchor: location.hash};
    } else {
        savedPosition = JSON.parse(JSON.stringify(history.state.siteHeadingAnchor));
    }
    assert.deepEqual(savedPosition, {hash: location.hash, top: gap - 12 + headingOffset, width: 320});

    markerTop = gap - 400;
    await show(localFile);
    assert.equal(markerTop, gap - 12);
    assert.equal(offsetCorrections, 1);
    await show(localFile);
    assert.equal(offsetCorrections, 1);

    document.documentElement.clientWidth = 390;
    markerTop = gap - 400;
    await show(localFile);
    assert.equal(markerTop, gap - 400);
    document.documentElement.clientWidth = 320;

    let releaseLayout;
    window.MathJax = {startup: {promise: new Promise(resolve => { releaseLayout = resolve; })}};
    dispatch('pageshow', {persisted: false});
    dispatch('wheel');
    markerTop = gap - 500;
    releaseLayout();
    await finishLayout();
    assert.equal(markerTop, gap - 500);
    assert.equal(offsetCorrections, 1);
    stored.clear();
    assert.equal(scrollCount, 2);

    history.state = null;
    markerTop = gap - 400;
    await show();
    assert.equal(scrollCount, 2);
    assert.equal(markerTop, gap - 400);

    markerTop = gap;
    dispatch('pagehide');
    await show(localFile);
    assert.equal(scrollCount, 2);

    for (const [type, data] of [['wheel'], ['pointerdown'], ['keydown', {key: 'PageDown'}]]) {
        let releaseLayout;
        window.MathJax = {startup: {promise: new Promise(resolve => { releaseLayout = resolve; })}};
        dispatch('pageshow', {persisted: false});
        dispatch(type, data);
        markerTop = gap - 400;
        releaseLayout();
        await finishLayout();
        assert.equal(scrollCount, 2);
        assert.equal(markerTop, gap - 400);
    }

    markerTop = gap - 28;
    navigation = 'navigate';
    await show();
    assert.equal(scrollCount, 2);
}
(async () => {
    for (const kind of ['canonical', 'named', 'alias']) {
        for (const supportsEntryKey of [false, true]) await check(kind, supportsEntryKey);
    }
    for (const kind of ['canonical', 'figure', 'exercise']) await check(kind, true, 'http:');
    await check('canonical', false, 'http:');
})().catch(error => { console.error(error); process.exitCode = 1; });
'''
        subprocess.run(["node", "-e", js], input=build_site.SITE_NAVIGATION_SCRIPT,
                       text=True, check=True)

    @unittest.skipUnless(shutil.which("node"), "Node.js is required for the inline layout test")
    def test_inline_math_keeps_units_without_splitting_english_abbreviations(self):
        js = '''
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const script = fs.readFileSync(process.argv[1], 'utf8');
function group(mathText, prose, lang) {
    let grouped = '';
    const host = {clientWidth: 320};
    const rect = () => ({width: 1});
    const text = {nodeType: 3, data: prose, splitText: length => { grouped = prose.slice(0, length); }};
    const math = {textContent: mathText, nextSibling: text, before() {}, getBoundingClientRect: rect,
        closest: selector => selector.startsWith('p,') ? host : null};
    const root = {querySelectorAll: selector => selector.startsWith('mjx-container') ? [math] : []};
    const document = {documentElement: {lang}, querySelectorAll: () => [root],
        createTreeWalker: () => ({nextNode: () => null}), createElement: () => ({append() {}}),
        createRange: () => ({setStart() {}, setEnd() {}, getBoundingClientRect: rect})};
    const window = {addEventListener() {}};
    vm.runInNewContext(script, {window, document, Node: {TEXT_NODE: 3}, NodeFilter: {SHOW_TEXT: 4},
        getComputedStyle: () => ({})});
    window.ArrayTutorialLayout.apply();
    return grouped;
}
for (const [math, prose, expected] of [
    ['wᴴRw', ' s.t. the constraint', ''], ['x', ' s.d. of the measurement', ''],
    ['1', ' s. t. the constraint', ''], ['1', ' s.\u00a0t. the constraint', ''],
    ['x', ' V is the source vector', ''], ['x', ' m, n denote indices', ''],
    ['x', ' deg of freedom', ''], ['1', ' s of speech', ' s'],
    ['(6,5,3)', ' m, with four microphones', ' m,'], ['12', ' V at the input', ' V'],
    ['80', ' dB SPL at the source', ' dB SPL'], ['42', ' dBA.', ' dBA.'],
    ['-3', ' dB(A) at the input', ' dB(A)'], ['-3', ' dB(half-power)', ' dB'],
    ['20', ' μPa (reference pressure)', ' μPa'], ['20', ' µPa at the source', ' µPa'],
    ['0.04', ' m—sensor spacing', ' m'], ['-2.113', ' dB—', ' dB'],
    ['x', ' m—an index here', ''],
    ['16', ' kHznoise is a variable name', ''], ['20', ' µPascal is written out', ''],
    ['10', ' mV/Pa, measured', ' mV/Pa,'], ['x', ', and let the next term vary', ','],
]) assert.equal(group(math, prose, 'en'), expected, prose);
assert.equal(group('0.8', ' s 后播放。', 'zh-CN'), ' s');
assert.equal(group('343', ' m/s。', 'zh-CN'), ' m/s。');
assert.equal(group('-3', ' dB（半功率点）', 'zh-CN'), ' dB');
assert.equal(group('16', ' kHz（宽带）', 'zh-CN'), ' kHz');
assert.equal(group('0.04', ' m——阵元间距', 'zh-CN'), ' m');
assert.equal(group('1.865', ' m（', 'zh-CN'), ' m');
assert.equal(group('x', '\\n, following a new line', 'en'), '');
'''
        subprocess.run(["node", "-e", js, str(ROOT / "scripts/inline_layout.js")], check=True)

    @unittest.skipUnless(shutil.which("node"), "Node.js is required for the audio jump test")
    def test_course_audio_jump_retries_only_timed_out_track_and_accepts_end(self):
        js = r'''
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');

function events(properties = {}) {
    const listeners = {};
    return Object.assign({
        addEventListener(event, callback) { (listeners[event] ||= []).push(callback); },
        emit(event) { for (const callback of listeners[event] || []) callback(); },
    }, properties);
}

function track(name) {
    const media = events({
        seekable: { length: 1, start: () => 0, end: () => 10 },
        readyState: 1, networkState: 2, seeking: false, error: null,
        loadCount: 0, time: 0, paused: false,
        pause() { this.paused = true; },
        load() {
            this.loadCount++;
            this.seeking = false;
            this.readyState = 0;
            this.seekable.length = 0;
            this.time = 0;
        },
        getAttribute() { return name; },
        finishSeek() { this.seeking = false; this.emit('seeked'); },
    });
    return Object.defineProperty(media, 'currentTime', {
        get() { return this.time; },
        set(seconds) { this.time = seconds; this.seeking = true; },
    });
}

const [file, zhI18nPath, enI18nPath] = process.argv.slice(1);
const source = fs.readFileSync(file, 'utf8');
const locales = [
    { lang: 'zh-CN', i18nPath: zhI18nPath, reachedPattern: /已同步定位/ },
    { lang: 'en', i18nPath: enI18nPath, reachedPattern: /Moved all three/ },
];

for (const { lang, i18nPath, reachedPattern } of locales) {
    const i18nText = fs.readFileSync(i18nPath, 'utf8');
    const clips = ['raw', 'sum', 'adaptive'].map(track);
    const button = events({ dataset: { courseSeek: '7' } });
    const status = { textContent: '' };
    const jumps = { querySelector: () => status, querySelectorAll: () => [button] };
    let timeout;
    const context = {
        window: events({ dispatchEvent() {} }),
        document: {
            documentElement: { lang },
            querySelectorAll: selector => (selector === '.course-audio-grid audio' ? clips : []),
            querySelector: selector => (selector === '.course-audio-jumps' ? jumps : null),
            getElementById: name => (name === 'course-home-i18n' ? { textContent: i18nText } : { textContent: name }),
        },
        HTMLMediaElement: { NETWORK_LOADING: 2 },
        setTimeout(callback) { timeout = callback; },
        clearTimeout() {},
    };
    vm.runInNewContext(source, context);
    button.emit('click');
    clips[0].finishSeek();
    clips[1].finishSeek();
    assert(clips[2].seeking);
    timeout();
    assert(status.textContent.includes('adaptive'));
    assert.deepEqual(clips.map(clip => clip.loadCount), [0, 0, 0]);

    button.emit('click');
    assert.deepEqual(clips.map(clip => clip.loadCount), [0, 0, 1]);
    clips[2].readyState = 1;
    clips[2].seekable.length = 1;
    clips[2].emit('loadedmetadata');
    clips[2].finishSeek();
    assert(clips.every(clip => clip.currentTime === 7 && clip.paused && !clip.seeking));
    assert.match(status.textContent, reachedPattern);

    button.dataset.courseSeek = '10';
    button.emit('click');
    clips.forEach(clip => clip.finishSeek());
    assert(clips.every(clip => clip.currentTime === 10 && clip.paused && !clip.seeking));
    assert.match(status.textContent, reachedPattern);
    assert.deepEqual(clips.map(clip => clip.loadCount), [0, 0, 1]);
}
'''
        subprocess.run([
            "node", "-e", js,
            str(ROOT / "scripts" / "course_home" / "shared" / "home.js"),
            str(ROOT / "scripts" / "i18n" / "zh.json"),
            str(ROOT / "scripts" / "i18n" / "en.json"),
        ], check=True)

    def test_chapter_and_course_home_language_links_allow_plain_tab(self):
        pages = (
            (build_site.PAGE, build_site.with_course_landing, "导读与导航", "en",
             "site_en"),
            (build_site_en.PAGE_EN, build_site_en.with_course_landing_en,
             "Course Overview", "zh", "site"),
        )
        for template, landing, crumb, peer_key, peer_dir in pages:
            with self.subTest(edition=crumb):
                peer = {
                    f"{peer_key}_url": f"https://nanless.github.io/microphone-array-tutorial/{peer_dir}/index.html",
                    f"{peer_key}_peer": f"../{peer_dir}/index.html",
                }
                chapter = template.format(title="Course", css="", crumb=crumb, home_href="index.html",
                                          source_digest="", inline_layout_script="", site_navigation_script="",
                                          sidebar="", toc="", body="", pn="", **peer)
                self.assertEqual(chapter.count('<a class="lang-switch" tabindex="0" href='), 1)
                home = landing(chapter)
                self.assertNotIn('class="lang-switch"', home)
                self.assertEqual(home.count('<a class="course-lang" tabindex="0" href='), 1)

    def test_site_adds_a_single_original_link_to_an_unlinked_numbered_figure(self):
        cases = [
            (build_site.render, build_site.SRC, "../figures", "查看原尺寸图"),
            (build_site_en.render_en, build_site_en.SRC_EN, "../figures_en", "View full-size figure"),
        ]
        for render, folder, prefix, label in cases:
            unlinked = f"{prefix}/fig62_imaging_psf.png"
            explicit = f"{prefix}/fig110_damas_vs_cleansc.png"
            wrapped = f"{prefix}/fig109_acoustic_camera_pipeline.png"
            original = f"{prefix}/unused/../fig110_damas_vs_cleansc.png?view=full#diagram"
            text = (f'## Test chapter\n\n![Unlinked figure]({unlinked})\n\n'
                    f'![An explicit original]({explicit})\n\n[Existing original]({original})\n\n'
                    f'<p><a href="05_beamforming.md"><img src="{wrapped}" alt="Already linked"></a></p>\n\n'
                    '![Remote numbered figure](https://example.com/figures/fig98_remote.png)\n\n'
                    f'![Unnumbered local PNG]({prefix}/overview.png)')
            with self.subTest(locale=prefix):
                html, _ = render(text, folder / "12_acoustic-imaging.md")
                self.assertEqual(html.count('class="figure-original"'), 1)
                self.assertIn(f'<a class="figure-original" tabindex="0" href="{unlinked}"><img', html)
                self.assertIn(f'<span class="figure-original-label">{label}</span></a>', html)
                self.assertIn(f'{explicit}?view=full#diagram">Existing original</a>', html)
                self.assertIn(f'<a href="05_beamforming.html"><img src="{wrapped}"', html)

    def test_executable_lab_link_preserves_language_query_and_fragment(self):
        link = '<a href="../assets/readme/lab/array-lab.html#mode">Lab</a>'
        for folder, render, book, query in [
            (build_site.SRC, build_site.rewrite_site_links, build_pdf.rewrite_repository_links, ''),
            (build_site_en.SRC_EN, build_site_en.rewrite_site_links_en, build_pdf_en.rewrite_repository_links_en, '?lang=en')
        ]:
            source = folder / '00a_quickstart.md'
            self.assertIn(f'href="../assets/readme/lab/array-lab.html{query}#mode"', render(link, source))
            url = 'https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html'
            self.assertIn(f'href="{url}{query}#mode"', book(link, source))
            explicit = link.replace('.html#mode', '.html?lang=zh#mode')
            self.assertIn('array-lab.html?lang=zh#mode', render(explicit, source))
            self.assertIn('/blob/main/', render(link.replace('array-lab.html', 'README.md'), source))

    def test_inequality_with_a_divisor_cannot_start_an_html_tag(self):
        source = r"$$0 \le r<N/4,\quad x=1 \tag{0-16}$$" + "\n\n" + r"Later $a > b$."
        _, math = shield_math(source)
        self.assertIn(source.splitlines()[0], math)
        self.assertIn(r"$a > b$", math)
        self.assertIn(r"r\lt N/4", render_markdown(source))

    def test_math_punctuation_only_in_published_math(self):
        self.assertEqual(math_punctuation_issues('中文。 `$x。$`\n\n~~~\n$x。$\n~~~\n\n    $x。$'), [])
        self.assertEqual(math_punctuation_issues('正常范围 $1$～$3$。'), [])
        self.assertEqual(len(math_punctuation_issues(r'中文公式 $x\text{。}$。')), 1)
        self.assertEqual(len(math_punctuation_issues('公式\n\n$$x，y$$')), 1)

    def test_cjk_punctuation_forms_and_math_symbols(self):
        for mark in "［］．「」『』︰﹐～":
            with self.subTest(mark=mark):
                self.assertEqual(len(math_punctuation_issues(f"式子 $x{mark}y$。")), 1)
                self.assertEqual(math_punctuation_issues(f"中文{mark}。示例：`$x{mark}y$`"), [])
        # Latin math punctuation, common Unicode math operators, and legitimate
        # Japanese letters aren't evidence of a misplaced Chinese punctuation mark.
        self.assertEqual(math_punctuation_issues('$A[k] · x ⋅ y × z ≤ α ≈ ∑ 高さ$。'), [])



class EnglishParagraphControls(unittest.TestCase):
    def test_geometry_paragraph_and_formula_tokens(self):
        normal = ('A compact array fits into a small enclosure, but its microphones receive low frequencies '
                  'at nearly the same phase. Even after the channels are aligned, a low tone can remain '
                  'strong in the output. Compare the aligned waveform with the input at the same volume, '
                  'and note the aperture, frequency, and noise field before interpreting the result.')
        equation = ' $' + ' + '.join(r'\cos(\theta_k)' for _ in range(45)) + '$'
        references = ' [experiment](https://example.org/an/especially/long/path/to/the/measurement)'
        report = style_lint.lint_text(normal + equation + references, 'en.md', english=True)
        self.assertEqual(report.soft_counts['long_para'], 0)
        self.assertEqual(style_lint.english_paragraph_length(r'Use Fig. 1 for $x + y$. Run `np.sum(x)` now.'), (8, 2))
        self.assertEqual(style_lint.lint_text(normal + equation, 'zh.md').soft_counts['long_para'], 0)

    def test_single_sentence_and_multi_sentence_reading_limits(self):
        for words, trailing, should_warn in [(120, '', False), (121, '', True),
                                             (235, ' Another idea.', False), (241, ' Another idea.', True)]:
            with self.subTest(words=words, trailing=trailing):
                prose = ' '.join(['signal'] * words) + '.' + trailing
                report = style_lint.lint_text(prose, 'sample.md', english=True)
                self.assertEqual(bool(report.soft_counts['long_para']), should_warn)


@unittest.skipUnless(shutil.which("node"), "Node.js is required for the PDF speech rule test")
class PdfEnglishSpeech(unittest.TestCase):
    def test_known_annotations_and_unknown_text(self):
        js = '''
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const context = vm.createContext({window: {}});
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8'), context);
const speech = vm.runInContext('englishFormulaSpeech', context);
assert.equal(speech("left parenthesis 对 边 comma 邻 边 right parenthesis", "1"),
             "left parenthesis opposite side comma adjacent side right parenthesis");
assert.equal(speech("Subscript normal 球 normal 头 Baseline", "2"), "Subscript spherical head Baseline");
assert.equal(speech("217 万", "3"), "217 times ten thousand");
assert.equal(speech("StartFraction x Over 2 EndFraction", "4"), "StartFraction x Over 2 EndFraction");
assert.throws(() => speech("x 未 声 明", "5"), /Untranslated.*5/);
'''
        subprocess.run(['node', '-e', js, str(ROOT/'scripts/pdf_math.js')], check=True)
