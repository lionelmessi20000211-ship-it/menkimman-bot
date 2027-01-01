(() => {
  const shell = document.getElementById("arcade"),
    root = document.getElementById("mathGame").attachShadow({ mode: "open" });
  const group = telegramStartParam.startsWith("mathg_")
    ? telegramStartParam.slice(6)
    : "";
  let dispose,
    invitation = telegramStartParam.startsWith("mathd_")
      ? telegramStartParam.slice(6)
      : "";
  for (const event of ["clubexit", "close"])
    shell.addEventListener(event, () => dispose?.());
  function question(seed, i) {
    let state = ((seed + 7919 * i) % 2147483646) + 1;
    function draw(n) {
      state = (state * 48271) % 2147483647;
      return state % n;
    }
    const extra = Math.min(Math.floor(i / 6), 3);
    for (;;) {
      let total = 1 + draw(3),
        text = String(total);
      for (let j = 0; j <= extra; j++) {
        const term = 1 + draw(3),
          plus = draw(2);
        total += plus ? term : -term;
        text += (plus ? "+" : "−") + term;
      }
      if (total >= 1 && total <= 3)
        return {
          text,
          total,
          limit: Math.max(1400, 3500 - 85 * i) + 450 * extra,
        };
    }
  }
  window.openMath = () => {
    dispose?.();
    root.innerHTML = `<style>
 *{box-sizing:border-box} [hidden]{display:none!important}
 main{margin-top:12px;background:radial-gradient(ellipse at top,#512639,transparent 70%),#201524;border-radius:20px;padding:18px 14px;color:#fff6e7;font:600 14px system-ui;user-select:none}
 nav,footer,li{display:flex;gap:8px;align-items:center;justify-content:space-between}
 nav{color:#eac4bc;font-size:13px}strong{font-size:20px;color:#ffcf76}
 article{display:grid;justify-items:center;align-content:center;min-height:clamp(165px,33dvh,300px)}
 svg{height:clamp(62px,14dvh,115px);filter:drop-shadow(0px 7px 0px #170f1d)}
 h2{font:900 clamp(31px,9vw,44px) Arial;margin:12px 0 0;letter-spacing:-1px}
 p{color:#efd3d2;line-height:1.5;margin:8px auto;max-width:265px}
 button{border-radius:14px;border:1px solid #825264;background:#3f263b;color:inherit;font:700 15px system-ui;min-height:46px;cursor:pointer;touch-action:manipulation;width:100%}
 button:active{transform:translateY(2px)}button:disabled{opacity:.65}
 #go,#keys button{background:#ffc56e;border:0;color:#36192b;box-shadow:0 4px #bf663c;font-size:19px;min-height:51px}
 footer{margin-top:16px}
 #keys{display:grid;gap:12px;padding-bottom:6px}
 #keys button{font:900 28px Arial;background:linear-gradient(90deg,#ffd47d var(--left),#fff1da var(--left))}
 #keys button.hit{background:#80f1c8;box-shadow:0 4px #268a79}
 #clock{height:6px;background:#614050;border-radius:4px;overflow:hidden;margin:15px 0}
 #bar{height:100%;background:#80f1c8;transform-origin:left}
 ol{list-style:none;margin:12px 0;padding:0;max-height:38dvh;overflow:auto}
 li{padding:9px;border-bottom:1px solid #704258;overflow-wrap:anywhere;text-align:left}
 #status{color:#ffd597;font-size:13px}#status:empty{display:none}
 @media(max-height:570px){article{min-height:110px}svg{display:none}main{padding:10px}}
 #duel,#find,#ready,#invite,#again{background:#92f0d9;color:#1e2131;font-weight:900;margin-top:12px}
 #duelPanel{padding:10px 0}#duelPanel button{margin-top:12px}
 #versus{display:grid;grid-template-columns:1fr auto 1fr;gap:12px;align-items:center}
 #versus div{min-width:0;padding:12px 5px;background:#331f36;border-radius:15px;color:#96f8db}
 #versus div:last-child{color:#ffbb83}
 #versus span{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
 #versus b{font-size:30px}#dTitle{font-size:clamp(24px,7.2vw,36px);margin-top:24px}
 #dBar{height:7px;background:#72405b;overflow:hidden;border-radius:6px;margin:18px auto 4px}
 #dFill{height:100%;background:#87efd6;transform-origin:left}
 #dKeys button{display:block;background:#ffd381;color:#32192c;font-size:26px;min-height:52px}
 #dKeys .chosen{background:#84f4ce;opacity:1}
 #leave{background:transparent;border:0;color:#eabfb9}
 #teamPlay{margin-top:12px;background:#51354a;border-color:#ca8066;color:#ffdc9f}
 #menu footer{margin-top:10px}
 #versus small{color:#ff8292;font-size:17px;display:block;letter-spacing:3px}
 #rev{background:#ffc56e;color:#301524}
 #dTitle{overflow-wrap:anywhere}
 @media(max-height:760px){article{min-height:140px}svg{height:70px}h2{margin-top:6px}main{padding:12px}}
 </style>
 <main><nav><span>Ball <strong id="score">0</strong></span><span>Rekord <strong id="best">…</strong></span></nav>
 <section id="game"><article>
 <svg viewBox="0 0 140 120" aria-hidden="true"><g stroke="#160e20" stroke-width="5" stroke-linejoin="round"><path d="M37 71Q9 85 10 48M103 71Q131 85 130 48" stroke="#ff976a" fill="none"/><rect x="28" y="6" width="84" height="108" rx="18" fill="#f48a60"/><rect x="29" y="6" width="82" height="99" rx="16" fill="#ffbc72"/><rect x="38" y="17" width="64" height="37" rx="10" fill="#331f36"/><path id="face" d="M52 30v6m36-6v6M63 38q7 9 14 0" stroke-linecap="round" stroke="#9ffae1" fill="none"/><path d="M41 68h59m-59 20h40" stroke-width="13" stroke-dasharray="15 7"/><rect x="85" y="81" width="15" height="14" rx="4" fill="#88efd0" stroke-width="3"/></g></svg>
 <h2 id="sum">1+2=3</h2><p id="hint">Vaqt tugamasidan 1, 2 yoki 3 ni tanlang. Tezroq javobga ko‘proq ball!</p></article>
 <div id="play" hidden><div id="clock"><div id="bar"></div></div><div id="keys"><button>1</button><button>2</button><button>3</button></div></div>
 <section id="menu"><button id="go">Yakka o‘ynash</button><button id="duel">Duel · 1 × 1</button><button id="teamPlay">Guruhda o‘ynash</button><footer><button id="rank">Reyting</button><button id="share">Taklif qilish</button></footer></section></section>
 <section id="duelPanel" hidden>
 <div id="versus"><div><span>Siz</span><b id="mine"></b><small id="myHP"></small></div>VS<div><span id="opponent"></span><b id="theirs"></b><small id="theirHP"></small></div></div>
 <h2 id="dTitle"></h2><p id="dDesc"></p>
 <div id="dBar"><div id="dFill"></div></div>
 <div id="dKeys"><button>1</button><button>2</button><button>3</button></div>
 <button id="find">Raqib topish</button><button id="create">Do‘st bilan o‘ynash</button>
 <button id="invite">Do‘stni taklif qilish</button><button id="ready">Tayyorman</button>
 <button id="rev">Revansh</button><button id="again">Yangi duel</button><button id="leave">Dueldan chiqish</button></section>
 <section id="board" hidden><h2>Reyting</h2><footer><button id="global">Umumiy</button><button id="local" hidden>Guruh</button></footer><p id="own"></p><ol></ol><p>Guruh reytingi uchun guruhda <b>/race math</b> yuboring.</p><button id="back">Qaytish</button></section>
 <p id="status" role="status"></p></main>`;
    const $ = (id) => root.getElementById(id);
    let active = true,
      run = null,
      answers = [],
      lastGain = 0,
      points = 0,
      q,
      start,
      frame,
      base,
      seq = 0,
      best = 0,
      pending = null;
    // Short synthesized game cues. Unlock on the player's own gesture, before network calls.
    const soundButton = document.createElement("button");
    soundButton.id = "mathSound";
    shell.querySelector("header form").before(soundButton);
    let muted = mkStore.getItem("math-muted") === "1",
      audio,
      master,
      warned = false,
      picked = false;
    function enabled() {
      return !muted && settings.sound && !settings.quiet && settings.volume > 0;
    }
    function paintSound() {
      soundButton.textContent = enabled() ? "🔊" : "🔇";
      soundButton.setAttribute("aria-pressed", String(enabled()));
      soundButton.setAttribute(
        "aria-label",
        enabled() ? "Ovozni o‘chirish" : "Ovozni yoqish",
      );
    }
    function unlock() {
      if (!enabled() || !active) return;
      try {
        if (!audio) {
          const Context = window.AudioContext || window.webkitAudioContext;
          if (!Context) return;
          audio = new Context();
          master = audio.createGain();
          master.connect(audio.destination);
        }
        if (audio.state !== "running") audio.resume().catch(() => {});
      } catch {}
    }
    const effects = {
      go: [420, 1020, 0.15],
      correct: [690, 1080, 0.105],
      first: [810, 1390, 0.13],
      wrong: [250, 102, 0.21, "triangle"],
      timeout: [470, 86, 0.33, "triangle"],
      win: [440, 1620, 0.42],
      lose: [320, 68, 0.42, "triangle"],
      tick: [820, 630, 0.06],
      tap: [370, 540, 0.045],
    };
    function cue(name) {
      if (
        !active ||
        !enabled() ||
        !master ||
        document.hidden ||
        (name === "tick" && !settings.tick)
      )
        return;
      const [from, to, duration, type = "sine"] = effects[name];
      const t = audio.currentTime,
        osc = audio.createOscillator(),
        gain = audio.createGain();
      master.gain.value = Math.min(1, settings.volume / 100);
      osc.type = type;
      osc.frequency.setValueAtTime(from, t);
      osc.frequency.exponentialRampToValueAtTime(to, t + duration);
      gain.gain.setValueAtTime(0, t);
      gain.gain.linearRampToValueAtTime(
        name === "tick" ? 0.065 : 0.15,
        t + 0.008,
      );
      gain.gain.exponentialRampToValueAtTime(0.0001, t + duration);
      osc.connect(gain).connect(master);
      osc.start(t);
      osc.stop(t + duration + 0.01);
    }
    soundButton.onclick = () => {
      if (!settings.sound || settings.quiet || !settings.volume) {
        $("status").textContent =
          "Sozlamalarda ovozni yoqing va jim rejimni o‘chiring.";
        return;
      }
      muted = !muted;
      mkStore.setItem("math-muted", muted ? "1" : "0");
      paintSound();
      if (muted) {
        if (master) master.gain.value = 0;
      } else {
        unlock();
        cue("correct");
      }
    };
    paintSound();
    const main = root.querySelector("main");
    main.addEventListener("click", unlock, true);
    async function api(action, data = {}) {
      const r = await fetch("/api/math", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ auth: initData, group, action, ...data }),
        keepalive: action === "finish",
      });
      if (!r.ok) throw TypeError("Internetni tekshiring.");
      const res = await r.json();
      if (res.error) throw Error(res.error);
      if (active) {
        base = res.base;
        best = Math.max(best, res.best);
        $("best").textContent = best;
      }
      return res;
    }
    const error = (e) => {
      if (active) $("status").textContent = e.message || "Ulanish uzildi.";
    };
    function tick() {
      const left = Math.max(0, 1 - (performance.now() - start) / q.limit);
      if (!left) return end("Vaqt tugadi");
      if (!warned && left * q.limit <= 600) {
        warned = true;
        cue("tick");
      }
      $("bar").style.transform = "scaleX(" + left + ")";
      $("bar").style.background = left < 0.25 ? "#ff6067" : "#80f1c8";
      $("keys").style.setProperty("--left", left * 100 + "%");
      frame = requestAnimationFrame(tick);
    }
    function next() {
      warned = false;
      q = question(run.seed, answers.length);
      $("sum").textContent = q.text + "=?";
      $("hint").textContent =
        answers.length +
        1 +
        "-misol · " +
        (q.limit / 1000).toFixed(1) +
        " s" +
        (answers.length ? " · +" + lastGain : "");
      start = performance.now();
      tick();
    }
    function answer(n) {
      if (!run) return;
      const ms = Math.floor(performance.now() - start);
      if (ms < 70) return;
      if (ms >= q.limit) return end("Vaqt tugadi");
      if (n !== q.total) return end("Xato javob");
      cancelAnimationFrame(frame);
      cue("correct");
      answers.push([n, ms]);
      lastGain = 10 + Math.floor(((q.limit - ms) * 10) / q.limit);
      points += lastGain;
      $("score").textContent = points;
      const key = $("keys").children[n - 1];
      key.classList.add("hit");
      setTimeout(() => key.classList.remove("hit"), 110);
      if (answers.length === 5000) return end("Barakalla!");
      next();
    }
    function end(reason) {
      cancelAnimationFrame(frame);
      cue(
        reason === "Xato javob"
          ? "wrong"
          : reason === "Vaqt tugadi"
            ? "timeout"
            : "win",
      );
      pending = { run: run.run, answers };
      run = null;
      $("play").hidden = true;
      $("menu").hidden = false;
      $("sum").textContent = q.text + "=" + q.total;
      $("hint").textContent =
        reason +
        " · " +
        answers.length +
        " ta to‘g‘ri javob" +
        (answers.length
          ? " · O‘rtacha " +
            (
              answers.reduce((sum, item) => sum + item[1], 0) /
              answers.length /
              1000
            ).toFixed(2) +
            " s"
          : "");
      save();
    }
    async function save() {
      $("duel").disabled = $("go").disabled = true;
      $("rank").disabled = true;
      $("status").textContent = "Saqlanmoqda…";
      try {
        const result = await api("finish", pending);
        if (!active) return;
        pending = null;
        $("status").textContent =
          points && result.best === points ? "Rekordingizga yetdingiz!" : "";
      } catch (e) {
        if (!(e instanceof TypeError)) pending = null;
        error(e);
      }
      if (active) {
        $("duel").disabled = $("go").disabled = $("rank").disabled = false;
        $("go").textContent = pending ? "Qayta saqlash" : "Yana o‘ynash";
      }
    }
    $("go").onclick = async () => {
      if (pending) return save();
      $("duel").disabled = $("go").disabled = $("rank").disabled = true;
      $("status").textContent = "Tayyorlanmoqda…";
      try {
        const data = await api("start");
        if (!active) return;
        cue("go");
        run = data;
        answers = [];
        points = 0;
        $("score").textContent = 0;
        $("status").textContent = "";
        $("play").hidden = false;
        $("menu").hidden = true;
        next();
      } catch (e) {
        error(e);
      }
      if (active)
        $("rank").disabled = $("duel").disabled = $("go").disabled = false;
    };
    Array.from($("keys").children).forEach(
      (b, i) => (b.onclick = () => answer(i + 1)),
    );
    async function board(local) {
      const id = ++seq;
      $("game").hidden = true;
      $("board").hidden = false;
      $("local").hidden = !group;
      $("global").disabled = !local;
      $("local").disabled = local;
      const list = root.querySelector("ol");
      list.replaceChildren();
      $("own").textContent = "Yuklanmoqda…";
      $("status").textContent = "";
      try {
        const data = await api("board", { local });
        if (!active || id !== seq) return;
        $("own").textContent = data.top.length
          ? "Sizning rekordingiz · " + data.own
          : "Birinchi rekordni siz o‘rnating!";
        data.top.forEach(([name, value], i) => {
          const li = document.createElement("li"),
            b = document.createElement("strong");
          li.textContent = i + 1 + ". " + name;
          b.textContent = value;
          li.append(b);
          list.append(li);
        });
      } catch (e) {
        if (active && id === seq) {
          $("own").textContent = "";
          error(e);
        }
      }
    }
    $("rank").onclick = () => board(!!group);
    $("global").onclick = () => board(false);
    $("local").onclick = () => board(true);
    $("back").onclick = () => {
      seq++;
      $("board").hidden = true;
      $("game").hidden = false;
      $("status").textContent = "";
    };
    $("teamPlay").onclick = () => {
      const url = (base || "https://t.me/menkimman1Bot") + "?startgroup=drive";
      if (tg?.openTelegramLink) tg.openTelegramLink(url);
      else window.open(url, "_blank", "noopener");
    };
    $("share").onclick = () => {
      if (!base) return;
      const link = base + "?startapp=math" + (group ? "g_" + group : "");
      const url =
        "https://t.me/share/url?url=" +
        encodeURIComponent(link) +
        "&text=" +
        encodeURIComponent("1+2=3 · Kim tezroq hisoblaydi?");
      if (tg?.openTelegramLink) tg.openTelegramLink(url);
      else window.open(url, "_blank");
    };
    let socket,
      timer,
      round = -1,
      lastText,
      inviteLink;
    function quit() {
      clearInterval(timer);
      round = -1;
      const old = socket;
      socket = null;
      old?.close();
    }
    function view(title, desc, buttons = []) {
      clearInterval(timer);
      round = -1;
      $("dTitle").textContent = title;
      $("dDesc").textContent = desc;
      $("dKeys").hidden = true;
      $("dBar").hidden = true;
      for (const id of ["find", "create", "invite", "ready", "again", "rev"])
        $(id).hidden = !buttons.includes(id);
    }
    function duelMenu() {
      quit();
      $("status").textContent = "";
      $("game").hidden = root.querySelector("nav").hidden = true;
      $("duelPanel").hidden = false;
      $("versus").hidden = true;
      view(
        "Duel 1×1",
        "3 ta jon · 500 ballgacha. Birinchi to‘g‘ri javob +20, ikkinchisi +10. Xato qilsangiz yoki vaqt tugasa, bir jon ketadi. Jonlar tugasa, yutqazasiz.",
        ["find", "create"],
      );
    }
    function clock(seconds, countdown) {
      let previous = 0;
      warned = false;
      const expiry = performance.now() + seconds * 1000;
      function draw() {
        const left = Math.max(0, expiry - performance.now());
        const second = Math.ceil(left / 1000);
        if (countdown && second > 0 && second !== previous) {
          previous = second;
          cue("tick");
        }
        if (!countdown && round >= 0 && !warned && left > 0 && left <= 600) {
          warned = true;
          cue("tick");
        }
        if (!countdown)
          $("dFill").style.background = left < 700 ? "#ff637e" : "#87efd6";
        if (countdown)
          $("dTitle").textContent = Math.ceil(left / 1000) || "Start!";
        else
          $("dFill").style.transform =
            "scaleX(" + left / (seconds * 1000) + ")";
        if (!left) {
          clearInterval(timer);
          round = -1;
          disableKeys(true);
        }
      }
      timer = setInterval(draw, 40);
      draw();
    }
    function disableKeys(value) {
      for (const key of $("dKeys").children) key.disabled = value;
    }
    function pick(value) {
      if (round < 0 || socket?.readyState !== 1) return;
      picked = true;
      cue("tap");
      socket.send(JSON.stringify({ kind: "answer", value, round }));
      round = -1;
      disableKeys(true);
      $("dKeys").children[value - 1].classList.add("chosen");
      $("dDesc").textContent = "Javobingiz · " + value;
    }
    function connect(mode, code) {
      quit();
      view("Duel", "Ulanmoqda…");
      const ws = (socket = new WebSocket(
        (location.protocol === "https:" ? "wss://" : "ws://") +
          location.host +
          "/api/math/duel",
      ));
      ws.onopen = () => {
        if (socket === ws)
          ws.send(JSON.stringify({ auth: initData, mode, code }));
      };
      let finished = false;
      ws.onclose = () => {
        if (socket === ws) {
          quit();
          if (finished) {
            $("rev").hidden = true;
            return;
          }
          view("Aloqa uzildi", "Internetni tekshiring.", ["again"]);
        }
      };
      ws.onmessage = (e) => {
        if (socket !== ws) return;
        const d = JSON.parse(e.data);
        if (d.kind === "error") {
          quit();
          return view("Duel", d.text, ["again"]);
        }
        const me = d.me,
          opp = 1 - me;
        $("versus").hidden = d.names.length < 2;
        $("opponent").textContent = d.names[opp] || "";
        $("mine").textContent = d.scores[me];
        $("theirs").textContent = d.scores[opp];
        const hearts = (n) => "♥".repeat(n) + "♡".repeat(3 - n);
        $("myHP").textContent = hearts(d.lives[me]);
        $("theirHP").textContent = hearts(d.lives[opp]);
        if (d.kind === "rematch") {
          $("rev").hidden = d.requested === me;
          $("dDesc").textContent =
            d.requested === me
              ? "Raqibning roziligi kutilmoqda…"
              : "Raqib revansh taklif qildi!";
        } else if (d.kind === "lobby") {
          if (d.names.length === 1) {
            inviteLink = d.base + "?startapp=mathd_" + d.code;
            view(
              "Duel 1×1",
              d.public
                ? "Raqib qidirilmoqda…"
                : "Do‘stingizga havolani yuboring.",
              d.public ? [] : ["invite"],
            );
          } else {
            const ready = d.ready.includes(me);
            view(
              "Raqib topildi",
              ready
                ? "Raqib tayyor bo‘lishini kuting…"
                : "Ikkalangiz tayyor bo‘lgach, duel boshlanadi.",
              ready ? [] : ["ready"],
            );
          }
        } else if (d.kind === "countdown") {
          finished = false;
          view("", "Tayyorlaning!");
          clock(d.seconds, true);
        } else if (d.kind === "ask") {
          picked = false;
          if (d.round === 0) cue("go");
          lastText = d.text;
          view(
            d.text + "=?",
            d.sudden
              ? "Hal qiluvchi misol!"
              : d.round +
                  1 +
                  "-misol · " +
                  d.seconds.toFixed(1) +
                  " s · 500 ballgacha",
          );
          round = d.round;
          $("dKeys").hidden = $("dBar").hidden = false;
          disableKeys(false);
          for (const key of $("dKeys").children) key.classList.remove("chosen");
          clock(d.seconds, false);
        } else if (d.kind === "result") {
          cue(
            d.final
              ? d.winner === me
                ? "win"
                : "lose"
              : d.gain[me] === 20
                ? "first"
                : d.gain[me]
                  ? "correct"
                  : picked
                    ? "wrong"
                    : "timeout",
          );
          const describe = (i) => (d.gain[i] ? "+" + d.gain[i] : "−1 ♥");
          const delta = "Siz " + describe(me) + " · Raqib " + describe(opp);
          const answer = lastText + "=" + d.target;
          if (d.final) {
            finished = true;
            view(
              d.winner === me ? "Siz yutdingiz!" : "Raqib yutdi",
              answer + " · " + delta,
              ["rev", "again"],
            );
          } else
            view(answer, d.sudden ? "Hisob teng · Hal qiluvchi misol!" : delta);
        } else if (d.kind === "left") {
          quit();
          if (finished) {
            $("rev").hidden = true;
            $("dDesc").textContent = "Raqib chiqib ketdi.";
            return;
          }
          if (d.started && me !== d.left) cue("win");
          view(
            d.started && me !== d.left ? "Siz yutdingiz!" : "Duel tugadi",
            me === d.left ? "Aloqa uzildi." : "Raqib chiqib ketdi.",
            ["again"],
          );
        }
      };
    }
    $("duel").onclick = $("again").onclick = duelMenu;
    $("find").onclick = () => connect("find");
    $("create").onclick = () => connect("create");
    $("rev").onclick = () => {
      if (socket?.readyState === 1)
        socket.send(JSON.stringify({ kind: "rematch" }));
    };
    $("ready").onclick = () => {
      if (socket?.readyState === 1)
        socket.send(JSON.stringify({ kind: "ready" }));
    };
    $("invite").onclick = () => {
      const url =
        "https://t.me/share/url?url=" +
        encodeURIComponent(inviteLink) +
        "&text=" +
        encodeURIComponent("1+2=3 · Duelga kir! Kim tezroq hisoblaydi?");
      if (tg?.openTelegramLink) tg.openTelegramLink(url);
      else window.open(url, "_blank");
    };
    $("leave").onclick = () => {
      quit();
      $("duelPanel").hidden = true;
      $("game").hidden = root.querySelector("nav").hidden = false;
    };
    Array.from($("dKeys").children).forEach(
      (button, i) => (button.onclick = () => pick(i + 1)),
    );
    if (invitation) {
      duelMenu();
      connect("join", invitation);
      invitation = "";
    }
    function key(e) {
      if (round >= 0 && !e.repeat && /^[123]$/.test(e.key)) pick(+e.key);
      if (run && !e.repeat && /^[123]$/.test(e.key)) answer(+e.key);
    }
    document.addEventListener("keydown", key);
    dispose = () => {
      quit();
      active = false;
      soundButton.remove();
      if (master) master.gain.value = 0;
      audio?.close().catch(() => {});
      cancelAnimationFrame(frame);
      document.removeEventListener("keydown", key);
      if (run && answers.length)
        api("finish", { run: run.run, answers }).catch(() => {});
      root.replaceChildren();
      dispose = null;
    };
    $("share").disabled = true;
    api("info")
      .then(() => {
        if (active) $("share").disabled = false;
      })
      .catch(error);
  };
})();
