(() => {
  const FALLBACK_I18N = {
    modeNotes: {
      mvdr: "Living-room noise suppression: the 4-mic array locks onto the left speaker and carves a quiet null toward the TV on the right.",
      left: "Basic delay-and-sum: aligning all four mics boosts the left speaker, while the TV sound from the right still leaks through.",
      right: "Steered toward the TV: simply changing the delay order lets the exact same 4-mic bar focus on the right side instead.",
    },
    scanLabels: {
      a: "A · Est. 35°, Optical Truth 34.4°",
      b: "B · Est. 16°, Optical Truth 18.5°",
    },
    seekStatus: {
      seeking: "Seeking to {time} s…",
      allReached: "Moved all three tracks to {time} s. Press Play on any track to compare.",
      partialReached: "Could not move {names} to {time} s. You can play the tracks that reached it or try the jump again.",
      noneReached: "The tracks could not reach {time} s. Try the jump again or use the player’s seek bar.",
      listSeparator: ", ",
    },
  };

  function resolveI18n() {
    const defaults = FALLBACK_I18N;
    const node = document.getElementById("course-home-i18n");
    if (!node || !node.textContent) return defaults;
    try {
      const parsed = JSON.parse(node.textContent);
      const source = parsed && typeof parsed === "object"
        ? (parsed.courseHome && typeof parsed.courseHome === "object" ? parsed.courseHome : parsed)
        : {};
      return {
        modeNotes: { ...defaults.modeNotes, ...(source.modeNotes || {}) },
        scanLabels: { ...defaults.scanLabels, ...(source.scanLabels || {}) },
        seekStatus: { ...defaults.seekStatus, ...(source.seekStatus || {}) },
      };
    } catch {
      return defaults;
    }
  }

  function formatMessage(template, values) {
    return String(template).replace(/\{(\w+)\}/g, (match, key) => (
      Object.prototype.hasOwnProperty.call(values, key) ? String(values[key]) : match
    ));
  }

  function revealHeaderToolsContainer(btn) {
    const container = btn && typeof btn.closest === "function"
      ? btn.closest(".course-header-tools")
      : null;
    if (container) container.hidden = false;
  }

  const i18n = resolveI18n();

  const searchBtns = [...document.querySelectorAll("[data-course-search-open]")];
  if (searchBtns.length) {
    const hasSiteSearch = Boolean(
      window.MaspSearch ||
      document.querySelector('script[src*="search.js"]')
    );
    if (hasSiteSearch) {
      for (const btn of searchBtns) {
        btn.hidden = false;
        revealHeaderToolsContainer(btn);
        btn.addEventListener("click", () => {
          if (window.MaspSearch && typeof window.MaspSearch.open === "function") {
            window.MaspSearch.open();
          } else {
            window.dispatchEvent(new CustomEvent("masp:open-search"));
          }
        });
      }
    }
  }

  const convBtns = [...document.querySelectorAll('[data-masp-conv-toggle="1"]')];
  if (convBtns.length) {
    const hasSiteConventions = Boolean(
      document.body &&
      document.body.classList &&
      document.body.classList.contains("course-page") &&
      (window.MaspGlossary || document.querySelector('script[src*="glossary.js"]'))
    );
    if (hasSiteConventions) {
      for (const btn of convBtns) {
        btn.hidden = false;
        revealHeaderToolsContainer(btn);
        btn.addEventListener("click", () => {
          if (window.MaspGlossary && typeof window.MaspGlossary.toggleDrawer === "function") {
            window.MaspGlossary.toggleDrawer();
          } else {
            window.dispatchEvent(new CustomEvent("masp:toggle-conventions"));
          }
        });
      }
    }
  }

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
  if (scene) {
    const switches = scene.querySelector(".course-switch");
    const arrival = scene.querySelector(".course-arrival");
    const sources = [...scene.querySelectorAll("[data-course-source]")];
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
    const replay = scene.querySelector("[data-course-replay]");
    const modeNotes = i18n.modeNotes;
    if (switches) switches.hidden = false;

    function animate() {
      scene.classList.remove("course-playing");
      if (reduced.matches) return;
      // Resolve the removed state before restarting the finite animation.
      void scene.offsetWidth;
      scene.classList.add("course-playing");
    }

    function motionPreferenceChanged() {
      if (replay) replay.hidden = reduced.matches;
      animate();
    }

    for (const button of sources) {
      button.addEventListener("click", () => {
        const side = button.dataset.courseSource;
        scene.dataset.source = side;
        for (const option of sources) option.setAttribute("aria-pressed", String(button === option));
        if (arrival) {
          arrival.textContent = button.dataset.courseNote || modeNotes[side] || modeNotes.mvdr;
        }
        animate();
      });
    }
    if (replay) replay.addEventListener("click", animate);
    reduced.addEventListener("change", motionPreferenceChanged);
    motionPreferenceChanged();
  }

  const localization = document.querySelector(".course-localization");
  if (localization) {
    const scanSwitch = localization.querySelector(".course-scan-switch");
    const scanResult = localization.querySelector(".course-scan-result");
    const scanOptions = scanSwitch ? [...scanSwitch.querySelectorAll("[data-course-scan]")] : [];
    const scanLabels = i18n.scanLabels;
    if (scanSwitch) scanSwitch.hidden = false;
    for (const button of scanOptions) {
      button.addEventListener("click", () => {
        const source = button.dataset.courseScan;
        localization.dataset.scan = source;
        for (const option of scanOptions) option.setAttribute("aria-pressed", String(option === button));
        if (scanResult && scanLabels[source]) scanResult.textContent = scanLabels[source];
      });
    }
  }

  const clips = [...document.querySelectorAll(".course-audio-grid audio")];

  function pauseLocalClips(exceptClip) {
    for (const other of clips) {
      if (other !== exceptClip && !other.paused) other.pause();
    }
  }

  function notifyGlobalAudioStage(activeClip, idx) {
    const stage = window.MaspAudioStage;
    if (!stage) return;
    let ownerId = activeClip.dataset && activeClip.dataset.maspStageId;
    if (!ownerId) {
      ownerId = "course-home-locata-" + idx;
      if (activeClip.dataset) activeClip.dataset.maspStageId = ownerId;
    }
    if (typeof stage.claim === "function") {
      stage.claim(ownerId, () => {
        if (!activeClip.paused) activeClip.pause();
      });
    } else if (typeof stage.pauseAll === "function") {
      stage.pauseAll(ownerId);
    }
  }

  window.MaspCourseHome = {
    clips,
    pauseAll: () => pauseLocalClips(null),
  };

  clips.forEach((clip, idx) => {
    clip.addEventListener("play", () => {
      pauseLocalClips(clip);
      notifyGlobalAudioStage(clip, idx);
    });
  });

  const jumps = document.querySelector(".course-audio-jumps");
  if (jumps && clips.length) {
    const seekStatus = jumps.querySelector(".course-seek-status");
    const seekCopy = i18n.seekStatus;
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
      if (!seekStatus) return;
      if (matched === clips.length) {
        seekStatus.textContent = formatMessage(seekCopy.allReached, { time: seek.label });
      } else if (matched > 0) {
        const unanswered = clips.filter(track => !seek.reached.has(track) || track.error);
        const names = unanswered.map(track => {
          const labelNode = document.getElementById(track.getAttribute("aria-labelledby"));
          return labelNode ? labelNode.textContent : "";
        }).filter(Boolean);
        seekStatus.textContent = formatMessage(seekCopy.partialReached, {
          names: names.join(seekCopy.listSeparator),
          time: seek.label,
        });
      } else {
        seekStatus.textContent = formatMessage(seekCopy.noneReached, { time: seek.label });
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
        const seek = { label, seconds: Number(label), pending: new Set(clips), reached: new Set() };
        activeSeek = seek;
        seek.timer = setTimeout(() => {
          if (seek !== activeSeek) return;
          for (const clip of seek.pending) {
            timedOutTracks.add(clip);
            settleTrack(seek, clip, false);
          }
        }, seekTimeLimit);
        if (seekStatus) seekStatus.textContent = formatMessage(seekCopy.seeking, { time: label });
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
  }
})();
