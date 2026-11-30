import "./style.css";

const API_URL = "http://127.0.0.1:8000/api/chat";

const COURTS = [
  {
    badge: "Phổ biến",
    badgeCls: "bg-emerald-500/25 text-emerald-300",
    grad: "from-emerald-950/95 to-slate-900/95 hover:border-emerald-500/60",
    img: "/images/football.jpg",
    alt: "Sân bóng đá",
    title: "Sân Bóng Đá 5 & 7",
    desc: "Cỏ nhân tạo chuẩn • Có đèn LED",
    prompt: "Cho tôi xem thông tin, giá thuê và khung giờ trống của sân bóng đá mini 5 người?",
  },
  {
    badge: "Trong nhà",
    badgeCls: "bg-sky-500/25 text-sky-300",
    grad: "from-sky-950/95 to-slate-900/95 hover:border-sky-400/60",
    img: "/images/badminton.jpg",
    alt: "Sân cầu lông",
    title: "Sân Cầu Lông",
    desc: "Thảm PVC chống trượt • Thoáng mát",
    prompt: "Sân cầu lông trong nhà hiện có những khung giờ nào trống và giá bao nhiêu?",
  },
  {
    badge: "Mới mở",
    badgeCls: "bg-amber-500/25 text-amber-300",
    grad: "from-amber-950/95 to-slate-900/95 hover:border-amber-400/60",
    img: "/images/pickleball.jpg",
    alt: "Sân pickleball",
    title: "Sân Pickleball",
    desc: "Mặt sân Acrylic • Có cho thuê vợt",
    prompt: "Thông tin giá thuê sân Pickleball và dịch vụ thuê vợt đi kèm?",
  },
];

const QUICK_PROMPTS = [
  { label: "⚽ Giá sân bóng tối nay", prompt: "Bảng giá sân bóng đá 5 người khung giờ tối là bao nhiêu?" },
  { label: "🏸 Kiểm tra sân cầu lông", prompt: "Kiểm tra tình trạng sân cầu lông CRT-01" },
  { label: "📋 Chính sách đặt cọc & hủy sân", prompt: "Chính sách đặt cọc và hủy đổi lịch sân như thế nào?" },
  { label: "🔎 Tra cứu mã đơn BK-1001", prompt: "Tra cứu trạng thái đơn đặt sân BK-1001" },
];

const $ = (id) => document.getElementById(id);

const esc = (s = "") =>
  String(s).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  }[c]));

const fmtBot = (s = "") =>
  esc(s)
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/\n/g, "<br>");

let sessionId = "session_" + Date.now();
let currentUser = null;
let isRegister = false;
let isSending = false;

const scrollBottom = () =>
  requestAnimationFrame(() => {
    const el = $("chat-scroll");
    if (el) el.scrollTop = el.scrollHeight;
  });

const isMobile = () => window.innerWidth < 768;

function setDrawer(open) {
  if (!isMobile()) return;
  $("sidebar")?.classList.toggle("-translate-x-full", !open);
  $("sidebar")?.classList.toggle("translate-x-0", open);
  $("sidebar-backdrop")?.classList.toggle("hidden", !open);
}

function addMsg(html, isUser = false, isError = false) {
  const row = document.createElement("div");
  row.className = isUser ? "flex items-start justify-end gap-2.5" : "flex items-start gap-2.5";

  const bubble = isUser
    ? `<div class="max-w-[80%] rounded-2xl rounded-tr-sm bg-emerald-600 text-white px-4 py-3 text-sm leading-relaxed shadow-xs break-words">${html}</div><span class="px-2 py-1 rounded-lg bg-slate-200 text-slate-700 text-xs font-semibold shrink-0 mt-0.5">Bạn</span>`
    : `<span class="w-8 h-8 rounded-lg ${isError ? "bg-rose-600" : "bg-emerald-600"} text-white text-xs font-bold flex items-center justify-center shrink-0 mt-0.5">AI</span><div class="max-w-[85%] rounded-2xl rounded-tl-sm ${isError ? "bg-rose-50 border border-rose-200 text-rose-800" : "bg-white border border-slate-200 text-slate-800"} px-4 py-3 text-sm leading-relaxed shadow-xs break-words">${html}</div>`;

  row.innerHTML = bubble;
  $("chat-messages")?.appendChild(row);
  scrollBottom();
  return row;
}

const welcome = () => {
  const box = $("chat-messages");
  if (!box) return;
  box.innerHTML = "";
  addMsg(fmtBot("Chào bạn! Tôi là trợ lý ảo **SportsBot**. Bạn đang muốn tìm sân bóng đá, cầu lông, pickleball hay tra cứu mã đơn / quy định đặt sân?"));
};

function renderAuth() {
  const authArea = $("auth-area");
  if (!authArea) return;

  authArea.innerHTML = currentUser
    ? `<span class="px-3 py-1.5 rounded-lg bg-emerald-50 text-emerald-700 border border-emerald-200 text-xs font-medium max-w-[160px] truncate">${esc(currentUser)}</span><button id="btn-logout" type="button" class="px-3 py-1.5 rounded-lg border border-slate-200 hover:bg-slate-100 text-slate-600 text-xs font-medium cursor-pointer">Đăng xuất</button>`
    : `<button id="btn-login" type="button" class="px-4 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold cursor-pointer shadow-xs">Đăng nhập</button>`;

  $("btn-login")?.addEventListener("click", () => toggleModal(true, false));
  $("btn-logout")?.addEventListener("click", () => {
    currentUser = null;
    renderAuth();
    addMsg(fmtBot("Bạn đã đăng xuất khỏi phiên hiện tại."));
  });
}

function syncAuthMode() {
  $("auth-title").textContent = isRegister ? "Đăng ký SportsBot" : "Đăng nhập SportsBot";
  $("auth-subtitle").textContent = isRegister
    ? "Tạo tài khoản mới để đặt sân & lưu lịch sử"
    : "Đăng nhập để tra cứu đơn & lịch sử đặt sân";
  $("reg-name-wrap")?.classList.toggle("hidden", !isRegister);
  if ($("reg-name")) $("reg-name").required = isRegister;
  if (!isRegister && $("reg-name")) $("reg-name").value = "";
  $("btn-submit-auth").textContent = isRegister ? "Tạo tài khoản" : "Xác nhận đăng nhập";
  $("auth-switch-label").textContent = isRegister ? "Đã có tài khoản?" : "Chưa có tài khoản?";
  $("btn-switch-mode").textContent = isRegister ? "Đăng nhập" : "Đăng ký";
}

function toggleModal(open, registerMode = false) {
  isRegister = registerMode;
  syncAuthMode();
  $("login-modal")?.classList.toggle("hidden", !open);
  $("login-modal")?.classList.toggle("flex", open);
  if (open) {
    (isRegister ? $("reg-name") : $("login-identity"))?.focus();
  } else {
    $("login-form")?.reset();
  }
}

async function sendMessage(text) {
  const q = String(text || "").trim();
  if (!q || isSending) return;

  isSending = true;
  if ($("btn-send")) $("btn-send").disabled = true;
  if ($("chat-input")) $("chat-input").value = "";

  addMsg(esc(q), true);
  const loading = addMsg('<span class="text-slate-500">Đang tra cứu thông tin...</span>');

  try {
    const res = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: q, session_id: sessionId, user: currentUser }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    const sources = Array.isArray(data.sources) && data.sources.length
      ? `<div class="mt-2 pt-2 border-t border-slate-100 flex flex-wrap gap-1.5">${data.sources.map((s) => `<span class="text-[11px] px-2 py-0.5 rounded-md bg-slate-100 text-slate-600">${esc(s)}</span>`).join("")}</div>`
      : "";
    loading.remove();
    addMsg(`<div>${fmtBot(data.reply || data.answer || "Đã nhận phản hồi từ máy chủ.")}</div>${sources}`);
  } catch {
    loading.remove();
    addMsg(esc("Không kết nối được máy chủ SportsBot. Hãy kiểm tra Backend FastAPI đã chạy chưa."), false, true);
  } finally {
    isSending = false;
    if ($("btn-send")) $("btn-send").disabled = false;
    $("chat-input")?.focus();
  }
}

function initStaticLists() {
  const courtContainer = $("court-cards");
  if (courtContainer) {
    courtContainer.innerHTML = COURTS.map(
      (c) => `<button type="button" data-prompt="${esc(c.prompt)}" class="quick-prompt w-full text-left group relative rounded-xl overflow-hidden bg-gradient-to-br ${c.grad} p-3.5 border border-white/10 transition cursor-pointer">
        <img src="${esc(c.img)}" alt="${esc(c.alt)}" class="absolute inset-0 w-full h-full object-cover opacity-30 group-hover:opacity-45 group-hover:scale-105 transition duration-300 pointer-events-none" />
        <div class="relative z-10">
          <span class="inline-block text-[10px] font-semibold px-2 py-0.5 rounded-full ${c.badgeCls} mb-1.5">${esc(c.badge)}</span>
          <h3 class="font-semibold text-sm group-hover:text-white transition">${esc(c.title)}</h3>
          <p class="text-xs text-slate-200 mt-0.5">${esc(c.desc)}</p>
        </div>
      </button>`
    ).join("");
  }

  const promptContainer = $("quick-prompts");
  if (promptContainer) {
    promptContainer.innerHTML = QUICK_PROMPTS.map(
      (p) => `<button type="button" data-prompt="${esc(p.prompt)}" class="quick-prompt px-3 py-1.5 rounded-lg bg-white/10 hover:bg-white/20 text-xs font-medium transition cursor-pointer">${esc(p.label)}</button>`
    ).join("");
  }

  document.querySelectorAll(".quick-prompt").forEach((btn) => {
    btn.addEventListener("click", () => {
      setDrawer(false);
      sendMessage(btn.dataset.prompt);
    });
  });
}

$("btn-toggle-sidebar")?.addEventListener("click", () => {
  const sidebar = $("sidebar");
  if (!sidebar) return;
  if (isMobile()) {
    setDrawer(sidebar.classList.contains("-translate-x-full"));
  } else {
    sidebar.classList.toggle("hidden");
  }
});

$("sidebar-backdrop")?.addEventListener("click", () => setDrawer(false));

$("btn-new-chat")?.addEventListener("click", () => {
  sessionId = "session_" + Date.now();
  welcome();
  $("chat-input")?.focus();
});

$("chat-form")?.addEventListener("submit", (e) => {
  e.preventDefault();
  sendMessage($("chat-input")?.value);
});

$("btn-close-login")?.addEventListener("click", () => toggleModal(false));

$("login-modal")?.addEventListener("click", (e) => {
  if (e.target === $("login-modal")) toggleModal(false);
});

$("btn-switch-mode")?.addEventListener("click", () => toggleModal(true, !isRegister));

$("login-form")?.addEventListener("submit", (e) => {
  e.preventDefault();
  const id = $("login-identity")?.value.trim();
  const name = $("reg-name")?.value.trim();
  if (!id) return;
  currentUser = isRegister && name ? `${name} (${id})` : id;
  toggleModal(false);
  renderAuth();
  addMsg(
    fmtBot(
      isRegister
        ? `Đăng ký thành công và đã đăng nhập tài khoản **${currentUser}**. Chúc bạn đặt sân thuận lợi!`
        : `Đã đăng nhập với tài khoản **${currentUser}**. Bạn có thể hỏi nhanh lịch sử hoặc mã đơn đặt sân.`
    )
  );
});

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    toggleModal(false);
    setDrawer(false);
  }
});

window.addEventListener("resize", () => {
  if (!isMobile()) {
    $("sidebar-backdrop")?.classList.add("hidden");
    $("sidebar")?.classList.remove("-translate-x-full", "translate-x-0");
  }
});

initStaticLists();
renderAuth();
welcome();