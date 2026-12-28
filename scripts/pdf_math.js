/* PDF-only source-bound SVG mathematics. Fixed MathJax 3.2.2 / SRE 4.0.6. */
// SRE 4.0.6 supplies English structural speech. Its English rules spell
// Chinese annotations one ideograph at a time, sometimes spelling out a
// "normal" font prefix as well. Translate only these authored annotations;
// SRE continues to describe every operand, operator and matrix position.
const englishLabels = {
  "甲": "A", "乙": "B", "帧": "frames", "重叠": "overlap", "样本": "samples",
  "满足": "satisfies", "万": "times ten thousand", "亿": "times one hundred million",
  "个参数": "parameters", "常数": "constant", "球头": "spherical head",
  "或": "or", "通过": "pass", "失败": "fail", "证据不足": "insufficient evidence",
  "或指标缺失": "or a metric is missing", "对边": "opposite side", "邻边": "adjacent side",
  "若两两不相关": "if pairwise uncorrelated", "一阶远场平面波项": "first order far field plane wave term",
  "二阶球面波曲率项": "second order spherical wave curvature term", "复相量": "complex phasor",
  "一次和": "sum of the windows", "平方和": "sum of squares", "反例": "counterexample",
  "四帧平方和": "sum of squared windows over four frames", "误差缩减": "error reduction",
  "倍": "times", "最小特征值": "smallest eigenvalue", "双点": "two point", "平均": "mean",
  "时称": "means that", "一致性": "consistency", "弧度": "radians",
  "两级嵌套阵": "two level nested array", "原型互质阵": "prototype coprime array",
  "扩展互质阵": "extended coprime array", "其余频点帧": "remaining time frequency bins",
  "见式": "see equation", "线性项": "linear terms", "对角二次项": "diagonal quadratic terms",
  "跨时延交叉项": "cross terms between delays", "全阵共享参考": "reference shared by the array",
  "应用音源": "application audio", "系统混音": "system mix", "均衡": "equalization",
  "动态压缩": "dynamic range compression", "冲程": "excursion", "热保护与防削顶限幅": "thermal protection and anti-clipping limiter",
  "重采样": "resampling", "编解码": "codec", "功放与扬声器": "power amplifier and loudspeaker",
  "校正后重叠": "overlap after correction", "存在": "there exists", "其他情形": "otherwise",
  "年": "years", "对每个": "for each", "使": "such that", "抽取": "decimation",
  "插值": "interpolation", "期望形式": "expectation form", "互补松弛条件": "complementary slackness",
  "相位对齐": "phase alignment", "线性拟合": "linear fit", "时取": "then use",
  "全局上界": "global upper bound", "极小化代理": "minimize the surrogate",
  "切点紧贴": "equality at the point of tangency", "全局下界": "global lower bound",
  "步极大化": "step maximization", "步紧贴": "step equality at the point of tangency",
  "与位置无关": "position independent", "源间复干涉项": "inter-source complex interference term",
  "相干时非零": "nonzero when coherent",
  "麦": "mic", "精准保真": "exact distortionless preservation",
  "完全自消": "complete self-cancellation", "仍剩": "still leaves",
  "宽馒头": "broad mainlobe", "已直接跌穿归零": "drops below zero immediately",
  "其余格点": "remaining grid points", "安全拷贝": "safe copy",
  "纠偏复位": "divergence reset", "含身份切换": "including identity switches",
  "超时退役": "timeout retirement", "全网同一把空间刀": "network-wide shared spatial filter",
  "单通道维纳收缩": "single-channel Wiener shrinkage", "节点声像刻度": "node reference scale",
  "特例": "special case"
};
function englishFormulaSpeech(rawSpeech, identity) {
  const text = rawSpeech.replace(/\s+/g, " ").trim();
  const hanPhrase = /(?:normal )?\p{Script=Han}(?:(?: (?:normal )?)?\p{Script=Han})*/gu;
  return text.replace(hanPhrase, phrase => {
    const label = phrase.replace(/normal | /g, "");
    if (!Object.hasOwn(englishLabels, label))
      throw Error("Untranslated Chinese formula annotation in " + identity + ": " + label);
    return englishLabels[label];
  });
}

(function () {
  "use strict";
  async function loadMetricsFont() {
    await verifyAssetBytes({
      "output/chtml/fonts/woff-v2/MathJax_Math-Regular.woff":
        "c01d3321e89b403c4b811aa153c4e618eda3421f92d8a072a02c8d190782a191"
    });
    const loaded = await document.fonts.load('16px "MASP TeX Metrics"', "x");
    if (loaded.length !== 1 || loaded[0].status !== "loaded"
        || !document.fonts.check('16px "MASP TeX Metrics"', "x"))
      throw Error("Missing fixed SVG unit metrics font");
  }
  async function verifyAssetBytes(hashes) {
    for (const [name, expected] of Object.entries(hashes)) {
      const url = new URL("../scripts/vendor/mathjax-3.2.2/" + name, location.href);
      const bytes = await new Promise((resolve, reject) => {
        const request = new XMLHttpRequest();
        request.open("GET", url.href); request.responseType = "arraybuffer";
        request.onload = () => {
          if ((request.status !== 200 && !(url.protocol === "file:" && request.status === 0))
              || !request.response || !request.response.byteLength)
            reject(Error("Missing fixed mathematical resource: " + name));
          else resolve(request.response);
        };
        request.onerror = () => reject(Error("Cannot read fixed mathematical resource: " + name));
        request.send();
      });
      const digest = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)))
        .map(value => value.toString(16).padStart(2, "0")).join("");
      if (digest !== expected) throw Error("Mismatched fixed mathematical resource: " + name);
    }
  }
  async function repeatTableHeaderMath(staged) {
    // Chrome repeats replaced images when a print table header spans pages.
    const serializer = new XMLSerializer();
    const loads = [];
    for (const {root, svg} of staged) {
      if (!root.closest("thead th")) continue;
      const math = svg.cloneNode(true);
      // A standalone SVG image lacks the print document's CSS inheritance.
      for (const [index, label] of [...svg.querySelectorAll("text")].entries()) {
        math.querySelectorAll("text")[index].style.fontFamily = getComputedStyle(label).fontFamily;
      }
      math.style.color = getComputedStyle(svg).color;
      const image = document.createElement("img");
      image.alt = svg.getAttribute("aria-label");
      image.lang = svg.getAttribute("lang");
      image.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(serializer.serializeToString(math));
      image.className = "pdf-table-header-math";
      image.style.width = svg.getAttribute("width");
      image.style.verticalAlign = svg.style.verticalAlign;
      svg.replaceWith(image);
      loads.push(image.decode());
    }
    await Promise.all(loads);
  }
  async function prepare() {
    if (MathJax.version !== "3.2.2" || MathJax.startup.output.name !== "SVG")
      throw Error("Unexpected MathJax version or output");
    const sources = JSON.parse(document.getElementById("pdf-math-sources").textContent);
    const expected = new Map(sources.map(source => [source.id, source]));
    if (expected.size !== sources.length) throw Error("Duplicate math source identity");
    await verifyAssetBytes({
      "sre/mathmaps/base.json": "83311887b069476a6a4d0c6afe7f8e55075c85b44b029588739c0d835fc912b8",
      "sre/mathmaps/en.json": "19d9b309dc0d25d2bde2d3130bd3772b6d7c3f8316ebbd85306bef55ac89b2a7"
    });
    const wrappers = document.querySelectorAll("span[data-pdf-math-id]");
    if (wrappers.length !== sources.length) throw Error("Incomplete live mathematical sources");
    const engine = MathJax._.a11y.sre.Sre;
    await engine.setupEngine({locale: "en", domain: "mathspeak", style: "default"});
    await engine.sreReady();
    const setup = engine.engineSetup();
    if (setup.locale !== "en" || setup.domain !== "mathspeak")
      throw Error("Unexpected speech language or rule domain");
    const probe = '<math xmlns="http://www.w3.org/1998/Math/MathML"><mfrac><mrow><mi>a</mi><mo>+</mo><mi>b</mi></mrow><mi>c</mi></mfrac></math>';
    if (engine.toSpeech(probe).replace(/\s+/g, " ").trim() !== "StartFraction a plus b Over c EndFraction")
      throw Error("Mathematical speech rules did not initialize correctly");
    const staged = [], seen = new Set();
    for (const item of MathJax.startup.document.math) {
      const root = item.typesetRoot;
      const wrapper = root && root.closest("[data-pdf-math-id]");
      if (!wrapper || !root.isConnected || !wrapper.isConnected)
        throw Error("Unbound or detached mathematical content");
      const source = expected.get(wrapper.dataset.pdfMathId);
      if (!source || seen.has(source.id) || source.sha256 !== wrapper.dataset.pdfMathSha)
        throw Error("Unknown, repeated or mismatched mathematical source");
      const mml = MathJax.startup.toMML(item.root);
      if (/<merror(?:\s|>)/.test(mml)) throw Error("Unknown or invalid TeX: " + source.id);
      const rawSpeech = engine.toSpeech(mml);
      const speech = englishFormulaSpeech(rawSpeech, source.id);
      const svgs = root.querySelectorAll(":scope > svg");
      if (!speech || svgs.length !== 1 || !svgs[0].querySelector("path,text,rect,line,polygon"))
        throw Error("Missing speech or actual SVG paint: " + source.id);
      const decoder = document.createElement("textarea");
      decoder.innerHTML = source.tex.replace(/</g, "\\lt ");
      const tex = decoder.value.replace(/^\\*(\$\$?)/, "").replace(/\$\$?$/, "");
      if (item.math !== tex) throw Error("MathJax source differs from authored TeX: " + source.id);
      staged.push({source, root, wrapper, svg: svgs[0], mml, rawSpeech, speech});
      seen.add(source.id);
    }
    if (seen.size !== expected.size) throw Error("Incomplete mathematical rendering");
    // Assign export labels only after every source has succeeded. A partially
    // initialized Chrome print is subsequently rejected by the PDF source check.
    for (const {source, root, wrapper, svg, speech} of staged) {
      root.removeAttribute("aria-hidden");
      svg.removeAttribute("aria-hidden");
      svg.setAttribute("role", "img");
      svg.setAttribute("lang", "en");
      svg.setAttribute("aria-label", "MASP-MATH:" + source.id + ":" + source.sha256 + ":" + speech);
      for (const assistive of root.querySelectorAll("mjx-assistive-mml")) assistive.remove();
      wrapper.replaceWith(...wrapper.childNodes);
    }
    window.MaspPdfMath = staged.map(({source, mml, rawSpeech, speech}) => ({...source, mml, rawSpeech, speech}));
    await document.fonts.ready;
    ArrayTutorialLayout.apply();
    await repeatTableHeaderMath(staged);
    // Prevent wide multi-column auto-layout tables, indented blocks, or wide
    // tagged display formulas from widening the A4 print canvas (180 mm ≈ 680 px)
    // and triggering Chrome whole-document shrink-to-fit.
    const bodyRect = document.body.getBoundingClientRect();
    const maxTableWidth = Math.min(document.body.clientWidth || 680, 672);
    if (maxTableWidth > 0) {
      const bodyLeft = bodyRect.left;
      const bodyRight = bodyLeft + maxTableWidth;
      for (const table of document.querySelectorAll("table")) {
        const tr = table.getBoundingClientRect();
        if (tr.width > maxTableWidth + 1 || tr.right > bodyRight + 1) {
          const availTbl = Math.max(240, bodyRight - tr.left);
          table.style.tableLayout = "fixed";
          table.style.width = availTbl < maxTableWidth ? availTbl.toFixed(1) + "px" : "100%";
          table.style.maxWidth = "100%";
          table.style.fontSize = "7.6pt";
          for (const cell of table.querySelectorAll("th, td")) {
            cell.style.padding = "3px 4px";
            cell.style.overflowWrap = "anywhere";
          }
          for (const cell of table.querySelectorAll("th, td")) {
            const cw = Math.max(24, cell.clientWidth - 8);
            for (const media of cell.querySelectorAll("mjx-container svg, img.pdf-table-header-math")) {
              const r = media.getBoundingClientRect();
              if (r.width > cw + 0.5 && r.width > 0) {
                const ratio = cw / r.width;
                media.style.minWidth = "0";
                media.style.width = cw.toFixed(2) + "px";
                if (r.height > 0) media.style.height = (r.height * ratio).toFixed(2) + "px";
              }
            }
          }
        }
      }
      for (const mjx of document.querySelectorAll('mjx-container[jax="SVG"]')) {
        const svg = mjx.querySelector(":scope > svg");
        if (!svg) continue;
        const mr = mjx.getBoundingClientRect();
        const sr = svg.getBoundingClientRect();
        const curRight = Math.max(mr.right, sr.right);
        const curLeft = Math.min(mr.left, sr.left);
        const curW = Math.max(mr.width, sr.width);
        if (curRight > bodyRight + 0.5 && curW > 0) {
          const avail = Math.max(80, bodyRight - curLeft - 2);
          if (curW > avail) {
            const ratio = avail / curW;
            mjx.style.setProperty("min-width", "0", "important");
            svg.style.setProperty("min-width", "0", "important");
            mjx.style.setProperty("font-size", (ratio * 100).toFixed(2) + "%", "important");
            if (mjx.getAttribute("width") !== "full") {
              svg.style.width = avail.toFixed(2) + "px";
              if (sr.height > 0) svg.style.height = (sr.height * ratio).toFixed(2) + "px";
            }
          }
        }
      }
      for (const pre of document.querySelectorAll("pre")) {
        const pr = pre.getBoundingClientRect();
        if (pr.right > bodyRight + 1) {
          pre.style.boxSizing = "border-box";
          pre.style.maxWidth = Math.max(200, bodyRight - pr.left).toFixed(1) + "px";
          pre.style.overflowWrap = "anywhere";
        }
      }
    }
    document.documentElement.dataset.pdfMathReady = String(seen.size);
    return seen.size;
  }
  window.MathJax = {
    loader: {paths: {sre: "../scripts/vendor/mathjax-3.2.2/sre/mathmaps"},
      load: ["a11y/sre", "[tex]/boldsymbol"]},
    tex: {inlineMath: [["$", "$"], ["\\(", "\\)"]], displayMath: [["$$", "$$"]],
      packages: {"[+]": ["boldsymbol"], "[-]": ["noundefined"]}},
    svg: {fontCache: "none"},
    startup: {pageReady: () => loadMetricsFont().then(() => MathJax.startup.defaultPageReady()).then(prepare)}
  };
})();
