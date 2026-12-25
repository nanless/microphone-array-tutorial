(() => {
  const peer = document.querySelector(".course-lang");
  if (peer && !peer.dataset.langPeer) {
    const peerURL = new URL(peer.href, location.href);
    const overviewAnchors = new Set(["main-content", "demo-listening", "audio-assets"]);
    function keepCoursePosition() {
      let anchor = location.hash.slice(1);
      try {
        anchor = decodeURIComponent(anchor);
      } catch {
        // A literal percent sign is also valid in an element ID.
      }
      const section = document.getElementById(anchor);
      const sharedSection = section && (section.closest(".course") || overviewAnchors.has(anchor));
      peerURL.hash = sharedSection ? encodeURIComponent(anchor) : "";
      peer.href = peerURL.href;
    }
    keepCoursePosition();
    window.addEventListener("hashchange", keepCoursePosition);
  }

  const scene = document.querySelector(".course-demo");
  const switches = scene.querySelector(".course-switch");
  const arrival = scene.querySelector(".course-arrival");
  const sources = [...scene.querySelectorAll("[data-course-source]")];
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const replay = scene.querySelector("[data-course-replay]");
  const modeNotes = {
    mvdr: "当前示例：MVDR 保持 −35° 目标 A 的幅度和相位，并把 +30° 干扰 B 方向的响应压低。",
    left: "延迟求和补齐 A 的到达时差（M1→M4），再将四路平均。输出仍含有一部分 B。白噪声增益为 6.02 dB。",
    right: "延迟求和改为对准 +30° 的 B（M4→M3→M2→M1）。A 在各路仍有时差，衰减多少取决于频率。",
  };
  switches.hidden = false;

  function animate() {
    scene.classList.remove("course-playing");
    if (reduced.matches) return;
    // Resolve the removed state before restarting the finite animation.
    void scene.offsetWidth;
    scene.classList.add("course-playing");
  }

  function motionPreferenceChanged() {
    replay.hidden = reduced.matches;
    animate();
  }

  for (const button of sources) {
    button.addEventListener("click", () => {
      const side = button.dataset.courseSource;
      scene.dataset.source = side;
      for (const option of sources) option.setAttribute("aria-pressed", String(button === option));
      arrival.textContent = modeNotes[side] || modeNotes.mvdr;
      animate();
    });
  }
  replay.addEventListener("click", animate);
  reduced.addEventListener("change", motionPreferenceChanged);
  motionPreferenceChanged();

  const localization = document.querySelector(".course-localization");
  const scanSwitch = localization.querySelector(".course-scan-switch");
  const scanResult = localization.querySelector(".course-scan-result");
  const scanOptions = [...scanSwitch.querySelectorAll("[data-course-scan]")];
  const scanLabels = {a: "A · 估计 35°，实测 34.4°", b: "B · 估计 16°，实测 18.5°"};
  scanSwitch.hidden = false;
  for (const button of scanOptions) {
    button.addEventListener("click", () => {
      const source = button.dataset.courseScan;
      localization.dataset.scan = source;
      for (const option of scanOptions) option.setAttribute("aria-pressed", String(option === button));
      scanResult.textContent = scanLabels[source];
    });
  }

  const clips = [...document.querySelectorAll(".course-audio-grid audio")];
  for (const clip of clips) {
    clip.addEventListener("play", () => {
      for (const other of clips) if (other !== clip) other.pause();
    });
  }

  const jumps = document.querySelector(".course-audio-jumps");
  const seekStatus = jumps.querySelector(".course-seek-status");
  const seekTimeLimit = 10000;
  const timedOutTracks = new WeakSet();
  let activeSeek;

  function settleTrack(seek, clip, reached) {
    if (seek !== activeSeek || !seek.pending.delete(clip)) return;
    if (reached) seek.reached.add(clip);
    if (seek.pending.size) return;

    clearTimeout(seek.timer);
    activeSeek = undefined;
    const matched = [...seek.reached].filter(track => !track.error).length;
    if (matched === clips.length) {
      seekStatus.textContent = `已同步定位到 ${seek.label} 秒。点击任一路的播放按钮即可试听。`;
    } else if (matched > 0) {
      const unanswered = clips.filter(track => !seek.reached.has(track) || track.error);
      const names = unanswered.map(track =>
        document.getElementById(track.getAttribute("aria-labelledby")).textContent
      );
      seekStatus.textContent = `${names.join("、")}未能跳到 ${seek.label} 秒。可试听已定位的录音，或再次点跳转重试。`;
    } else {
      seekStatus.textContent = `无法跳到 ${seek.label} 秒。再次点跳转可重试，也可使用播放器手动定位。`;
    }
  }

  function seekWhenReady(clip) {
    const seek = activeSeek;
    if (!seek?.pending.has(clip) || clip.error || clip.seeking) return false;
    const ranges = clip.seekable;
    for (let i = 0; i < ranges.length; i += 1) {
      if (ranges.start(i) <= seek.seconds && seek.seconds <= ranges.end(i)) {
        if (Math.abs(clip.currentTime - seek.seconds) < 0.01) {
          settleTrack(seek, clip, true);
        } else {
          clip.currentTime = seek.seconds;
        }
        return true;
      }
    }
    return false;
  }

  for (const clip of clips) {
    for (const event of ["loadedmetadata", "progress", "canplay", "canplaythrough", "seeked"]) {
      clip.addEventListener(event, () => seekWhenReady(clip));
    }
    clip.addEventListener("error", () => {
      if (activeSeek && clip.error) settleTrack(activeSeek, clip, false);
    });
  }

  jumps.hidden = false;
  for (const button of jumps.querySelectorAll("[data-course-seek]")) {
    button.addEventListener("click", () => {
      if (activeSeek) clearTimeout(activeSeek.timer);
      const label = button.dataset.courseSeek;
      const seek = {label, seconds: Number(label), pending: new Set(clips), reached: new Set()};
      activeSeek = seek;
      seek.timer = setTimeout(() => {
        if (seek !== activeSeek) return;
        for (const clip of seek.pending) {
          timedOutTracks.add(clip);
          settleTrack(seek, clip, false);
        }
      }, seekTimeLimit);
      seekStatus.textContent = `准备跳到 ${label} 秒…`;
      for (const clip of clips) {
        clip.pause();
        const timedOut = timedOutTracks.delete(clip);
        if (seekWhenReady(clip)) continue;
        // A stalled range request can leave seeking true with no MediaError.
        // Restart only a still-unavailable track after an explicit retry.
        if (timedOut || ((clip.error || clip.readyState === 0) &&
            clip.networkState !== HTMLMediaElement.NETWORK_LOADING)) {
          clip.preload = "auto";
          clip.load();
        }
      }
    });
  }
})();
