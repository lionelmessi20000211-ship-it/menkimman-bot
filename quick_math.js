(() => {
  const shell = document.getElementById("arcade"),
    root = document.getElementById("mathGame").attachShadow({ mode: "open" });
  const group = telegramStartParam.startsWith("mathg_")
    ? telegramStartParam.slice(6)
    : "";
  let dispose;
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
 </style>
 <main><nav><span>Ball <strong id="score">0</strong></span><span>Rekord <strong id="best">…</strong></span></nav>
 <section id="game"><article>
 <svg viewBox="0 0 140 120" aria-hidden="true"><g stroke="#160e20" stroke-width="5" stroke-linejoin="round"><path d="M37 71Q9 85 10 48M103 71Q131 85 130 48" stroke="#ff976a" fill="none"/><rect x="28" y="6" width="84" height="108" rx="18" fill="#f48a60"/><rect x="29" y="6" width="82" height="99" rx="16" fill="#ffbc72"/><rect x="38" y="17" width="64" height="37" rx="10" fill="#331f36"/><path id="face" d="M52 30v6m36-6v6M63 38q7 9 14 0" stroke-linecap="round" stroke="#9ffae1" fill="none"/><path d="M41 68h59m-59 20h40" stroke-width="13" stroke-dasharray="15 7"/><rect x="85" y="81" width="15" height="14" rx="4" fill="#88efd0" stroke-width="3"/></g></svg>
 <h2 id="sum">1+2=3</h2><p id="hint">Vaqt tugamasidan 1, 2 yoki 3 ni tanlang. Tezroq javobga ko‘proq ball!</p></article>
 <div id="play" hidden><div id="clock"><div id="bar"></div></div><div id="keys"><button>1</button><button>2</button><button>3</button></div></div>
 <section id="menu"><button id="go">Boshlash</button><footer><button id="rank">Reyting</button><button id="share">Taklif qilish</button></footer></section></section>
 <section id="board" hidden><h2>Reyting</h2><footer><button id="global">Umumiy</button><button id="local" hidden>Guruh</button></footer><p id="own"></p><ol></ol><p>Guruh reytingi uchun guruhda <b>/race math</b> yuboring.</p><button id="back">Qaytish</button></section>
 <p id="status" role="status"></p></main>`;
    const $ = (id) => root.getElementById(id);
    let active = true,
      run = null,
      answers = [],
      points = 0,
      q,
      start,
      frame,
      base,
      seq = 0,
      best = 0,
      pending = null;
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
      $("bar").style.transform = "scaleX(" + left + ")";
      $("bar").style.background = left < 0.25 ? "#ff6067" : "#80f1c8";
      $("keys").style.setProperty("--left", left * 100 + "%");
      frame = requestAnimationFrame(tick);
    }
    function next() {
      q = question(run.seed, answers.length);
      $("sum").textContent = q.text + "=?";
      $("hint").textContent = answers.length + 1 + "-misol";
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
      answers.push([n, ms]);
      points += 10 + Math.floor(((q.limit - ms) * 10) / q.limit);
      $("score").textContent = points;
      const key = $("keys").children[n - 1];
      key.classList.add("hit");
      setTimeout(() => key.classList.remove("hit"), 110);
      if (answers.length === 5000) return end("Barakalla!");
      next();
    }
    function end(reason) {
      cancelAnimationFrame(frame);
      pending = { run: run.run, answers };
      run = null;
      $("play").hidden = true;
      $("menu").hidden = false;
      $("sum").textContent = q.text + "=" + q.total;
      $("hint").textContent =
        reason + " · " + answers.length + " ta to‘g‘ri javob";
      save();
    }
    async function save() {
      $("go").disabled = true;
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
        $("go").disabled = $("rank").disabled = false;
        $("go").textContent = pending ? "Qayta saqlash" : "Yana o‘ynash";
      }
    }
    $("go").onclick = async () => {
      if (pending) return save();
      $("go").disabled = $("rank").disabled = true;
      $("status").textContent = "Tayyorlanmoqda…";
      try {
        const data = await api("start");
        if (!active) return;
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
      if (active) $("rank").disabled = $("go").disabled = false;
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
    function key(e) {
      if (run && !e.repeat && /^[123]$/.test(e.key)) answer(+e.key);
    }
    document.addEventListener("keydown", key);
    dispose = () => {
      active = false;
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
