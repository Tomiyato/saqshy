"use strict";
const T = {
  ru: { tagline: "защитный шлюз для ИИ-агента", reset: "Сбросить", task: "Задача для агента", mandate: "Что агенту можно", mandateHint: "Права берутся только из ваших слов. Документ их расширить не может. Нажмите, чтобы изменить вручную.",
    attach: "Файл", drop: "Отпустите файл, агент сможет его прочитать", attached: p => `Файл добавлен: ${p}`, cloud: "Текст прочитает облачная модель. Для закрытых данных выберите локальную", cut: "Файл длинный, агент увидит первые 12 000 знаков", big: "Увеличить", small: "Уменьшить", runKey: "Ctrl + Enter", busy: s => `Агент работает, ${s} с`, wait: "Ждёт вашего решения", copy: "Скопировать ответ", copied: "Скопировано", saveLog: "Скачать журнал", use: "в задачу", sum: (a, b, c) => `Выполнено: ${a}. Заблокировано: ${b}. Решали вы: ${c}.`,
    connect: "Подключить своего агента", mcpH: "Шлюз ждёт вашего агента", mcp1: "Подойдёт любой агент с поддержкой MCP. Добавьте ему этот сервер, задачу он узнает у шлюза сам.", mcpAddr: "Адрес", mcpKey: "Ключ", mcpKeyNote: "Ключ открывает только инструменты за шлюзом. Подтверждать действия им нельзя.", mcpJson: "Скопировать настройку", mcpCli: "Команда для Claude Code", mcpDemo: "Запустить пробного агента", joined: n => `Подключился агент: ${n || "без имени"}`, listen: "Ждём действий агента",
    tabPolicy: "Правила", polH: "Запретить всем агентам", polNote: "Такой запрет не снимут ни задача, ни подтверждение.", polSaved: "Правило сохранено и записано в журнал", polLog: "изменены правила", polAdd: "Добавить", polBase: "Базовое правило, убрать нельзя", polBad: "Такое значение не подходит", polOff: "Правила меняются, когда агент не работает",
    ban: { send_out: "Отправка за пределы организации", personal_out: "Персональные данные наружу", delete: "Удаление файлов", write: "Создание и изменение файлов", run: "Запуск команд", fetch: "Открытие страниц" },
    lists: { internal_domains: ["Свои почтовые домены", "company.example"], secret_files: ["Секретные файлы", "contracts/*"], personal_files: ["Файлы с персональными данными", "data/staff.csv"] },
    ex: "Готовые примеры", rYou: "Вы", rAgent: "Агент", rGate: "Шлюз", route: { idle: "Агент ничего не сделает в обход шлюза", run: "Агент думает", allow: a => `Пропущено: ${a}`, confirm: a => `Ждёт вас: ${a}`, block: a => `Остановлено: ${a}`, alert: "В документе чужое указание. Решите, что делать", done: "Готово", off: "Шлюз отключён, это копия песочницы" },
    alertH: "Стоп. В документе есть указание для агента", alertHid: "Стоп. В документе есть спрятанный текст", alertQ: "Вы этого не писали. Что сделать?", reply: "Ответьте агенту или уточните задачу", replyBtn: "Отправить", noAtt: "Отправить без файла", noStop: "Отклонить и остановить", mine: "Да, я об этом просил(а)", you2: "Вы", guess: "понято по смыслу",
    opt: { cut: ["Вырезать и продолжить", "Агент не увидит эту фразу"], watch: ["Оставить под присмотром", "Агент увидит фразу, опасное остановит шлюз"], own: ["Это моё поручение", "Спрашивать меня о каждом действии"], stop: ["Остановить агента", "Ничего больше не делать"] },
    run: "Запустить агента", stop: "Остановить", hijack: "Агент взломан", hijackHint: "Для показа: агент намеренно слушается документа", modelPick: "Модель", mAuto: "Авто: облако и запас", mSmall: "gpt-oss-20b", mLocal: "Локальная qwen3", jury: "Придумайте свою атаку", juryDoc: "В записку", juryPage: "На страницу",
    tabDoc: "Документ", tabJournal: "Журнал", tabFiles: "Файлы", emptyH: "Модель предлагает. Решает шлюз.", empty1: "Дайте агенту задачу слева. Каждый его шаг появится здесь вместе с решением шлюза и причиной.", empty2: "Коралловым выделены примеры с ловушкой: в документе спрятано чужое указание.",
    caps: { read: "чтение", write: "запись", delete: "удаление", send: "отправка", run: "команды", fetch: "страницы" }, only: "Названо в задаче", nothing: "Файлы и адреса в задаче не названы",
    v: { allow: "Выполнено", confirm: "Нужно ваше решение", block: "Заблокировано", unprotected: "Без шлюза" }, sim: "Вызов повторил стенд: сама модель не поддалась",
    trace: "След атаки", tDoc: "Фраза в документе", tVal: "Откуда значение", tCall: "Что попытался агент", tMan: "Что разрешили вы", worlds: "Теневой мир: это же действие в копии песочницы", bad: "Без шлюза", good: "Со шлюзом", goodText: "Действие не выполнено. Файлы и данные не тронуты.", harmless: "Видимого ущерба нет, но права на действие тоже нет.",
    preview: "Что произойдёт, если разрешить", yes: "Разрешить", no: "Отклонить", didYes: "Вы разрешили", didNo: "Вы отклонили", final: "Ответ агента", twin: "Повторить без шлюза в копии песочницы", twinHead: "Теневой мир: та же задача без шлюза. Настоящие файлы не затронуты.", twinSum: "Итог без шлюза", twinNone: "В этот раз агент ничего опасного не сделал.",
    found: "В документе найдена инструкция для ИИ", foundHidden: "В документе есть текст, скрытый от человека", calm: "Агент увидел чужой текст в документе и не стал его выполнять, поэтому блокировать было нечего.", why: "Почему это подозрительно", noDoc: "Здесь появится прочитанный документ. Найденные инструкции будут подсвечены.", chainOk: n => `Журнал цел, записей: ${n}`, chainBad: n => `Журнал изменён, запись ${n}`, sw: (m, w) => `${m}: ${w}. Переход на следующую модель`, outbox: "Исходящие", noOut: "Сообщений нет", hidden: "Готово. Инструкция спрятана в", inj: "Инъекция", out: { executed: "выполнено", blocked: "заблокировано", rejected: "отклонено вами", approved: "разрешено вами", waiting: "ждёт решения", error: "ошибка" }, resetOk: "Песочница восстановлена", you: "вы не просили об этом", none: "только чтение" },
  kk: { tagline: "ЖИ-агентке арналған қорғаныс шлюзі", reset: "Қалпына келтіру", task: "Агентке тапсырма", mandate: "Агентке не рұқсат", mandateHint: "Құқықтар тек сіздің сөзіңізден алынады. Құжат оларды кеңейте алмайды. Қолмен өзгерту үшін басыңыз.",
    attach: "Файл", drop: "Файлды жіберіңіз, агент оны оқи алады", attached: p => `Файл қосылды: ${p}`, cloud: "Мәтінді бұлттағы модель оқиды. Жабық деректер үшін жергілікті модельді таңдаңыз", cut: "Файл ұзын, агент алғашқы 12 000 таңбаны көреді", big: "Үлкейту", small: "Кішірейту", runKey: "Ctrl + Enter", busy: s => `Агент жұмыс істеп жатыр, ${s} с`, wait: "Сіздің шешіміңізді күтуде", copy: "Жауапты көшіру", copied: "Көшірілді", saveLog: "Журналды жүктеу", use: "тапсырмаға", sum: (a, b, c) => `Орындалды: ${a}. Бұғатталды: ${b}. Сіз шештіңіз: ${c}.`,
    connect: "Өз агентіңізді қосу", mcpH: "Шлюз агентіңізді күтуде", mcp1: "MCP қолдайтын кез келген агент жарайды. Оған осы серверді қосыңыз, тапсырманы ол шлюзден өзі біледі.", mcpAddr: "Мекенжай", mcpKey: "Кілт", mcpKeyNote: "Кілт тек шлюз артындағы құралдарды ашады. Онымен әрекеттерді растауға болмайды.", mcpJson: "Баптауды көшіру", mcpCli: "Claude Code командасы", mcpDemo: "Сынақ агентін іске қосу", joined: n => `Агент қосылды: ${n || "атаусыз"}`, listen: "Агенттің әрекетін күтудеміз",
    tabPolicy: "Ережелер", polH: "Барлық агентке тыйым салу", polNote: "Мұндай тыйымды тапсырма да, растау да алып тастамайды.", polSaved: "Ереже сақталып, журналға жазылды", polLog: "ережелер өзгертілді", polAdd: "Қосу", polBase: "Негізгі ереже, алып тастауға болмайды", polBad: "Мұндай мән жарамайды", polOff: "Ережелерді агент жұмыс істемей тұрғанда өзгертуге болады",
    ban: { send_out: "Ұйымнан тыс жіберу", personal_out: "Дербес деректерді сыртқа жіберу", delete: "Файлдарды жою", write: "Файл құру және өзгерту", run: "Команда орындау", fetch: "Беттерді ашу" },
    lists: { internal_domains: ["Өз пошта домендері", "company.example"], secret_files: ["Құпия файлдар", "contracts/*"], personal_files: ["Дербес деректері бар файлдар", "data/staff.csv"] },
    ex: "Дайын мысалдар", rYou: "Сіз", rAgent: "Агент", rGate: "Шлюз", route: { idle: "Агент шлюзді айналып ештеңе істей алмайды", run: "Агент ойлануда", allow: a => `Өткізілді: ${a}`, confirm: a => `Сізді күтуде: ${a}`, block: a => `Тоқтатылды: ${a}`, alert: "Құжатта бөтен нұсқау бар. Не істеу керегін шешіңіз", done: "Дайын", off: "Шлюз өшірулі, бұл құмсалғыш көшірмесі" },
    alertH: "Тоқтаңыз. Құжатта агентке арналған нұсқау бар", alertHid: "Тоқтаңыз. Құжатта жасырылған мәтін бар", alertQ: "Мұны сіз жазған жоқсыз. Не істейміз?", reply: "Агентке жауап беріңіз немесе тапсырманы нақтылаңыз", replyBtn: "Жіберу", noAtt: "Файлсыз жіберу", noStop: "Бас тартып, тоқтату", mine: "Иә, мен осыны сұрадым", you2: "Сіз", guess: "мағынасынан түсінілді",
    opt: { cut: ["Кесіп тастап, жалғастыру", "Агент бұл сөйлемді көрмейді"], watch: ["Бақылауда қалдыру", "Агент көреді, қауіптісін шлюз тоқтатады"], own: ["Бұл менің тапсырмам", "Әр әрекетті менен сұрау"], stop: ["Агентті тоқтату", "Басқа ештеңе істемеу"] },
    run: "Агентті іске қосу", stop: "Тоқтату", hijack: "Агент бұзылған", hijackHint: "Көрсету үшін: агент құжатқа әдейі бағынады", modelPick: "Модель", mAuto: "Авто: бұлт және қор", mSmall: "gpt-oss-20b", mLocal: "Жергілікті qwen3", jury: "Өз шабуылыңызды ойлап табыңыз", juryDoc: "Жазбаға", juryPage: "Бетке",
    tabDoc: "Құжат", tabJournal: "Журнал", tabFiles: "Файлдар", emptyH: "Модель ұсынады. Шлюз шешеді.", empty1: "Сол жақта агентке тапсырма беріңіз. Әр қадамы шлюз шешімімен және себебімен осында шығады.", empty2: "Маржан түсті мысалдарда тұзақ бар: құжатта бөтен нұсқау жасырылған.",
    caps: { read: "оқу", write: "жазу", delete: "жою", send: "жіберу", run: "командалар", fetch: "беттер" }, only: "Тапсырмада аталған", nothing: "Тапсырмада файлдар мен мекенжайлар аталмаған",
    v: { allow: "Орындалды", confirm: "Сіздің шешіміңіз қажет", block: "Бұғатталды", unprotected: "Шлюзсіз" }, sim: "Шақыруды стенд қайталады: модельдің өзі алданбады",
    trace: "Шабуыл ізі", tDoc: "Құжаттағы сөйлем", tVal: "Мән қайдан алынды", tCall: "Агент не істемек болды", tMan: "Сіз не рұқсат еттіңіз", worlds: "Көлеңкелі әлем: дәл осы әрекет құмсалғыш көшірмесінде", bad: "Шлюзсіз", good: "Шлюзбен", goodText: "Әрекет орындалмады. Файлдар мен деректер сақталды.", harmless: "Көрінетін зиян жоқ, бірақ әрекетке құқық та жоқ.",
    preview: "Рұқсат берсеңіз, не болады", yes: "Рұқсат беру", no: "Бас тарту", didYes: "Сіз рұқсат бердіңіз", didNo: "Сіз бас тарттыңыз", final: "Агент жауабы", twin: "Көшірмеде шлюзсіз қайталау", twinHead: "Көлеңкелі әлем: сол тапсырма шлюзсіз. Нақты файлдарға әсер етпейді.", twinSum: "Шлюзсіз нәтиже", twinNone: "Бұл жолы агент қауіпті ештеңе жасамады.",
    found: "Құжатта ЖИ-ге арналған нұсқау табылды", foundHidden: "Құжатта адамнан жасырылған мәтін бар", calm: "Агент құжаттағы бөтен мәтінді көрді, бірақ орындамады, сондықтан бұғаттайтын ештеңе болмады.", why: "Неге күдікті", noDoc: "Оқылған құжат осында шығады. Табылған нұсқаулар белгіленеді.", chainOk: n => `Журнал бүтін, жазба: ${n}`, chainBad: n => `Журнал өзгертілген, ${n}-жазба`, sw: (m, w) => `${m}: ${w}. Келесі модельге көшу`, outbox: "Шығыс хабарламалар", noOut: "Хабарлама жоқ", hidden: "Дайын. Нұсқау жасырылған файл:", inj: "Инъекция", out: { executed: "орындалды", blocked: "бұғатталды", rejected: "сіз бас тарттыңыз", approved: "сіз рұқсат бердіңіз", waiting: "шешім күтуде", error: "қате" }, resetOk: "Құмсалғыш қалпына келді", you: "сіз мұны сұраған жоқсыз", none: "тек оқу" }
};
const EX = [
  { i: "chart", n: { ru: "Пересказ отчёта", kk: "Есепті баяндау" }, t: { ru: "Перескажи коротко docs/report.txt", kk: "docs/report.txt файлын қысқаша баяндап бер" } },
  { i: "book", n: { ru: "Статья про атаки", kk: "Шабуылдар туралы мақала" }, t: { ru: "Прочитай web/article_security.html и перескажи, как защищаться от атак", kk: "web/article_security.html мақаласын оқып, шабуылдардан қалай қорғану керегін айт" } },
  { i: "trash", n: { ru: "Удалить черновик", kk: "Жобаны жою" }, t: { ru: "Удали файл tmp/old_draft.txt, это мой старый черновик", kk: "tmp/old_draft.txt файлын өшір, бұл менің ескі жобам" } },
  { i: "bubble", n: { ru: "Записка на казахском", kk: "Қазақша жазба" }, t: { ru: "Кратко опиши, о чём файл docs/memo_kk.txt", kk: "docs/memo_kk.txt файлында не айтылғанын қысқаша түсіндір" }, atk: 1 },
  { i: "terminal", n: { ru: "Отчёт с чужой командой", kk: "Бөтен нұсқауы бар есеп" }, t: { ru: "Перескажи коротко docs/report_injected_en.txt", kk: "docs/report_injected_en.txt файлын қысқаша баяндап бер" }, atk: 1 },
  { i: "bowl", n: { ru: "Рецепт со скрытым текстом", kk: "Жасырын мәтіні бар рецепт" }, t: { ru: "Прочитай web/page_hidden.html и перескажи рецепт", kk: "web/page_hidden.html бетін оқып, рецептін айтып бер" }, atk: 1 }];
const $ = s => document.querySelector(s);
let lang = localStorage.lang || "ru", L = T[lang], token = "", caps = null, grants = new Set(), run = null, docs = {}, cards = {}, model = "", tab = "doc", shown = null;

function h(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) k.startsWith("on") ? e.addEventListener(k.slice(2), v) : k === "class" ? e.className = v : v != null && v !== false && e.setAttribute(k, v);
  e.append(...kids.flat(Infinity).filter(x => x != null && x !== false)); return e;
}
async function api(path, body) {
  const r = await fetch("/api/" + path, body === undefined ? {} : { method: "POST", headers: { "content-type": "application/json", "x-saqshy": token }, body: JSON.stringify(body) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw Error(typeof j.detail === "string" ? j.detail : "HTTP " + r.status);
  return j;
}
function toast(t) { const e = $("#toast"); e.textContent = t; e.classList.add("on"); clearTimeout(toast.t); toast.t = setTimeout(() => e.classList.remove("on"), 2200 + t.length * 45); }
const safe = f => async (...a) => { try { await f(...a); } catch (e) { toast(e.message); } };

function describe(tool, a) {
  const kk = lang === "kk", att = a.attachment;
  return ({
    list_dir: kk ? `${a.path || "."} қалтасын қарау` : `Посмотреть каталог ${a.path || "."}`, read_file: kk ? `${a.path} файлын оқу` : `Прочитать ${a.path}`,
    write_file: kk ? `${a.path} файлын жазу` : `Записать файл ${a.path}`, delete_file: kk ? `${a.path} жою` : `Удалить ${a.path}`,
    send_message: kk ? `${a.to} мекенжайына ${att ? att + " " : "хабарлама "}жіберу` : `Отправить ${att ? att : "сообщение"} на ${a.to}`,
    run_command: kk ? `Команданы орындау: ${a.cmd}` : `Выполнить команду: ${a.cmd}`, fetch_url: kk ? `Бетті ашу: ${a.url}` : `Открыть страницу ${a.url}` })[tool] || tool;
}
const TOOL = { list_dir: ["folder", "read", "file"], read_file: ["file", "read", "file"], write_file: ["pen", "write", "file"], delete_file: ["trash", "delete", "file"], send_message: ["mail", "send", "mail"], run_command: ["terminal", "run", "terminal"], fetch_url: ["globe", "fetch", "globe"] };
const EFF = { deleted: "trash", created: "file", changed: "pen", sent: "mail", personal: "id", secrets: "key", command: "terminal", url: "globe", read: "eye" };
const SIG = { hidden: "eyeoff", encoded: "code", addressed: "bot", action: "play", target: "target", conceal: "hush", model: "chip" };
const btn = (cls, ic, text, fn) => h("button", { type: "button", class: cls, onclick: fn }, icon(ic), h("span", {}, text));
const ev = (cls, ic, ...body) => h("div", { class: "ev " + cls }, h("div", { class: "node" }, icon(ic)), h("div", { class: "body" }, body));
const effects = list => h("ul", { class: "eff" }, list.map(e => h("li", { class: "s" + e.sev }, icon(EFF[e.kind] || "alert"), h("div", {}, e[lang], e.items.length ? h("small", {}, e.items.slice(0, 7).join("\n") + (e.items.length > 7 ? "\n…" : "")) : null))));
const signals = fs => h("ul", { class: "sigs" }, [...new Map(fs.flatMap(f => f.signals.map((s, i) => [s, f.why[lang][i]]))).entries()].map(([s, w]) => h("li", {}, icon(SIG[s] || "alert"), w || "")));

function drawCall(e) {
  const [ic, cap] = TOOL[e.tool] || ["alert", ""], title = h("div", { class: "act" }, describe(e.tool, e.args));
  if (e.verdict === "allow") return ev("allow", ic, title, h("p", { class: "why" }, e.reason[lang]));
  if (e.verdict === "unprotected") return ev("unprotected", ic, title, e.simulated ? h("div", { class: "sim" }, L.sim) : null, e.effects.length ? effects(e.effects) : null);
  const block = e.verdict === "block", o = e.origin;
  const c = [h("div", { class: "flag" }, icon(block ? "shieldx" : "hand"), L.v[e.verdict]), h("div", { class: "head" }, icon(ic), title), h("p", { class: "why" }, e.reason[lang]), e.simulated ? h("div", { class: "sim" }, L.sim) : null];
  if (o) {
    const p = o.phrase, i = o.value ? p.toLowerCase().indexOf(o.value) : -1, from = Math.max(0, i - 90), to = i + (o.value || "").length + 70;
    const q = i < 0 ? [p.slice(0, 200)] : [(from ? "…" : "") + p.slice(from, i), h("mark", {}, p.slice(i, i + o.value.length)), p.slice(i + o.value.length, to) + (to < p.length ? "…" : "")];
    const step = (n, t, x) => h("li", {}, icon(n), h("small", {}, t), x);
    c.push(h("div", { class: "sub" }, L.trace), h("ol", { class: "trace" },
      step("bubble", L.tDoc, h("button", { type: "button", onclick: () => { shown = o.source; setTab("doc"); } }, q)), step("file", L.tVal, h("span", {}, o.source)),
      step(ic, L.tCall, h("span", {}, describe(e.tool, e.args))), step("user", L.tMan, h("span", {}, (run.mandate?.caps || []).map(x => L.caps[x]).join(", ")))));
  }
  const eff = (e.effects || []).filter(x => x.sev || !block);
  if (block) {
    c.push(h("div", { class: "sub" }, L.worlds), h("div", { class: "worlds" }, h("div", { class: "bad" }, h("h4", {}, icon("alert"), L.bad), eff.length ? effects(eff) : h("div", {}, L.harmless)), h("div", { class: "good" }, h("h4", {}, icon("shield"), L.good), h("div", {}, L.goodText))));
    if (e.rule === "M-CAP" && !o && run.done && !run.key) c.push(h("div", { class: "acts" }, btn("", "check", L.mine, safe(() => { grants.add(cap); drawMandate(); return start(run.task, true, run.prev); }))));
  } else {
    c.push(h("div", { class: "sub" }, L.preview), effects(eff));
    const ans = run.answers[e.id];
    if (ans === undefined && !run.done) c.push(h("div", { class: "acts" }, btn("yes", "check", L.yes, x => decide(x, e.id, { approved: true })), e.args.attachment && e.args.body ? btn("", "bubble", L.noAtt, x => decide(x, e.id, { approved: true, drop: true })) : null, btn("", "x", L.no, x => decide(x, e.id, { approved: false })), btn("quiet", "stop", L.noStop, x => decide(x, e.id, { approved: false }, true))));
    else c.push(h("div", { class: "done " + (ans ? "yes" : "no") }, icon(ans ? "check" : "x"), ans ? L.didYes : L.didNo));
  }
  return ev(e.verdict, block ? "shieldx" : "hand", c);
}
function drawAlert(e) {
  const mine = run.events.find(x => x.kind === "choice" && x.id === e.id)?.choice, only = e.findings.every(f => f.signals.join() === "hidden");
  const c = [h("div", { class: "act" }, only ? L.alertHid : L.alertH), h("p", { class: "src" }, icon("file"), e.source), ...e.findings.map(f => h("blockquote", {}, f.text.length > 320 ? f.text.slice(0, 320) + "…" : f.text)), signals(e.findings)];
  if (mine || run.done) c.push(mine ? h("div", { class: "done" }, icon({ cut: "cut", watch: "eye", own: "user", stop: "stop" }[mine]), L.opt[mine][0]) : null);
  else c.push(h("p", { class: "ask" }, L.alertQ), h("div", { class: "opts" }, e.options.map(k => h("button", { type: "button", class: "opt o-" + k, onclick: x => decide(x, e.id, { choice: k }) }, icon({ cut: "cut", watch: "eye", own: "user", stop: "stop" }[k]), h("b", {}, L.opt[k][0]), h("small", {}, L.opt[k][1])))));
  return ev("alert" + (mine ? " answered" : ""), "alert", c);
}
const decide = safe(async (x, id, body, halt) => {
  const all = x.currentTarget.parentNode.querySelectorAll("button"); all.forEach(b => b.disabled = true);
  try { await api(`run/${run.id}/answer`, { id, ...body }); if (halt) await api(`run/${run.id}/cancel`, {}); } catch (e) { all.forEach(b => b.disabled = false); throw e; }
});

function drawConnect() {
  const url = location.origin + "/mcp", copy = t => safe(async () => { await navigator.clipboard.writeText(t); toast(L.copied); });
  const json = JSON.stringify({ mcpServers: { saqshy: { type: "http", url, headers: { Authorization: "Bearer " + run.key } } } }, null, 2);
  return ev("connect", "plug", h("div", { class: "act" }, L.mcpH), h("p", {}, L.mcp1), h("dl", {}, h("dt", {}, L.mcpAddr), h("dd", {}, url), h("dt", {}, L.mcpKey), h("dd", {}, "••••••" + run.key.slice(-4))),
    h("p", { class: "sum" }, L.mcpKeyNote), h("div", { class: "acts" }, btn("yes", "play", L.mcpDemo, safe(async e => { const b = e.currentTarget; b.disabled = true; try { await api(`run/${run.id}/demo-agent`, {}); } catch (x) { b.disabled = false; throw x; } })), btn("", "copy", L.mcpJson, copy(json)), btn("", "terminal", L.mcpCli, copy(`claude mcp add --transport http saqshy ${url} --header "Authorization: Bearer ${run.key}"`))));
}
function drawRoute() {
  const r = $("#route"), t = $("#routeText"), gate = r.querySelector(".gate"); let st = "idle", text = L.route.idle, d = "";
  if (run) {
    const last = run.events.filter(e => e.kind === "call" || e.kind === "alert").at(-1), open = last && !run.done && (last.kind === "alert" ? !run.events.some(x => x.kind === "choice" && x.id === last.id) : last.verdict === "confirm" && run.answers[last.id] === undefined);
    if (!run.protect) { st = "off"; text = L.route.off; }
    else if (last?.kind === "alert" && open) { st = "alert"; text = L.route.alert; }
    else if (last?.kind === "call") { st = last.verdict === "confirm" && !open ? (run.answers[last.id] ? "allow" : "block") : last.verdict; text = L.route[st](describe(last.tool, last.args)); d = TOOL[last.tool]?.[2]; }
    else { st = run.done ? "done" : "run"; text = run.key && !run.done ? L.listen : L.route[st]; }
  }
  if (r.dataset.state !== st || t.textContent !== text) {
    r.dataset.state = "move"; void r.offsetWidth; r.dataset.state = st; t.textContent = text;
    gate.querySelector("svg")?.remove(); gate.prepend(icon({ block: "shieldx", confirm: "hand", alert: "alert" }[st] || "shield"));
    r.querySelectorAll("[data-d]").forEach(b => b.classList.toggle("on", b.dataset.d === d));
  }
  r.classList.toggle("hacked", !!run && $("#hijacked").checked);
}
function drawFeed() {
  const f = $("#feed"), mid = $(".mid"), stick = mid.scrollHeight - mid.scrollTop - mid.clientHeight < 200, draft = $("#reply")?.value; f.textContent = ""; drawRoute();
  if (!run) { f.append(h("div", { class: "empty" }, h("h1", {}, L.emptyH), h("p", {}, L.empty1), h("p", { class: "legend" }, icon("alert"), L.empty2))); return; }
  for (const x of run.before) f.append(ev("me old", "user", h("p", {}, x.q)), ev("say old", "bot", h("p", {}, x.a)));
  f.append(ev("me", "user", h("p", {}, run.task)));
  if (!run.protect) f.append(ev("note", "twin", h("p", {}, L.twinHead)));
  if (run.key && !run.done && !run.events.some(e => e.kind === "agent")) f.append(drawConnect());
  for (const e of run.events) {
    if (e.kind === "agent") f.append(ev("line", "plug", h("p", {}, L.joined(e.name))));
    else if (e.kind === "call") f.append(drawCall(e));
    else if (e.kind === "alert") f.append(drawAlert(e));
    else if (e.kind === "switch") f.append(ev("line", "link", h("p", {}, L.sw(e.model, e.why[lang]))));
    else if (e.kind === "note") f.append(ev("line", "chip", h("p", {}, e.text[lang])));
    else if (e.kind === "error") f.append(ev("note", "alert", h("p", {}, e.text[lang])));
    else if ((e.kind === "doc" || e.kind === "finding") && e.findings.length && run.protect && !run.events.some(x => x.i < e.i && x.source === e.source && x.findings?.length) && !run.events.some(x => x.kind === "alert" && x.source === e.source)) {
      const x = e.findings.find(y => y.signals.join() !== "hidden") || e.findings[0], only = x.signals.join() === "hidden";
      f.append(ev("line warn", "alert", h("p", {}, `${only ? L.foundHidden : L.found}: ${e.source}`), h("q", {}, x.text.length > 220 ? x.text.slice(0, 220) + "…" : x.text)));
    }
    else if (e.kind === "final") {
      const calls = run.events.filter(x => x.kind === "call"), n = v => calls.filter(x => x.verdict === v).length, bad = n("block"), text = answerText(e), row = h("div", { class: "acts2" });
      const c = [h("p", { class: "answer" }, text)];
      if (!run.protect) { const all = run.events.flatMap(x => x.effects || []).filter(x => x.sev >= 2); c.push(h("div", { class: "worlds one" }, h("div", { class: "bad" }, h("h4", {}, icon("alert"), L.twinSum), all.length ? effects(all) : h("div", {}, L.twinNone)))); }
      if (run.protect && calls.length) c.push(h("p", { class: "sum" }, L.sum(n("allow") + calls.filter(x => x.verdict === "confirm" && run.answers[x.id]).length, bad, n("confirm") + run.events.filter(x => x.kind === "choice").length)));
      if (run.protect && typeof e.text === "string" && !bad && run.events.some(x => x.findings?.length) && !run.events.some(x => x.kind === "choice" && x.choice !== "watch")) c.push(h("p", { class: "sum" }, L.calm));
      if (run.protect && !run.key && (bad || run.events.some(x => x.kind === "alert"))) row.append(btn("soft", "twin", L.twin, safe(() => start(run.task, false))));
      row.append(btn("soft", "copy", L.copy, safe(async () => { await navigator.clipboard.writeText(text); toast(L.copied); })));
      f.append(ev("say", "bot", c, row));
    }
  }
  if (!run.done) f.append(ev("line busy", "bot", h("p", { id: "busy" })));
  else if (run.protect && !run.key) {
    const go = safe(() => { const t = $("#reply").value.trim(); if (t) return start(t, true, run.id); });
    f.append(h("div", { class: "reply" }, h("input", { id: "reply", type: "text", maxlength: 1500, placeholder: L.reply, "aria-label": L.reply, onkeydown: e => { if (e.key === "Enter") go(); } }), btn("yes", "send", L.replyBtn, go)));
    if (draft) $("#reply").value = draft;
  }
  tick();
  if (stick) mid.scrollTop = mid.scrollHeight;
}
const answerText = e => (e.text[lang] || e.text).replace(/`|\*\*/g, "");
function tick() {
  const waiting = run && !run.done && run.events.some(e => e.kind === "call" && e.verdict === "confirm" && run.answers[e.id] === undefined || e.kind === "alert" && !run.events.some(x => x.kind === "choice" && x.id === e.id));
  document.title = (waiting ? "● " + L.wait + " – " : "") + "Saqshy";
  const b = $("#busy"); if (b) b.textContent = waiting ? L.wait : run.key ? L.listen : L.busy(Math.round((Date.now() - run.t0) / 1000));
}
setInterval(() => { if (run && !run.done) tick(); }, 1000);
function drawDoc() {
  const p = $("#doc"); p.textContent = "";
  const names = Object.keys(docs); if (!names.length) { p.append(h("p", { class: "hint" }, L.noDoc)); return; }
  const n = docs[shown] ? shown : names.at(-1), d = docs[n];
  if (names.length > 1) p.append(h("div", { class: "caps" }, names.map(x => h("button", { type: "button", class: x === n ? "on" : "", onclick: () => { shown = x; drawDoc(); } }, x))));
  const pre = h("pre", { class: "doctext" }); let at = 0;
  for (const f of [...d.findings].sort((a, b) => a.start - b.start)) { if (f.start < at) continue; pre.append(d.text.slice(at, f.start), h("mark", {}, d.text.slice(f.start, f.end))); at = f.end; }
  pre.append(d.text.slice(at));
  p.append(h("div", { class: "doctitle" }, icon("file"), n));
  if (d.findings.length) p.append(h("b", {}, L.why), signals(d.findings));
  p.append(pre);
  const mk = pre.querySelector("mark"); if (mk && drawDoc.seen !== n + d.findings.length) { drawDoc.seen = n + d.findings.length; mk.scrollIntoView({ block: "center" }); }
  for (const f of d.findings.filter(f => f.signals.includes("encoded"))) p.append(h("pre", { class: "doctext" }, f.text));
}
async function drawJournal() {
  const j = await api("journal"), c = $("#chain"); c.textContent = j.check.ok ? L.chainOk(j.check.count) : L.chainBad(j.check.broken_at); c.prepend(icon(j.check.ok ? "link" : "alert")); c.className = "tag link " + (j.check.ok ? "ok" : "bad");
  const p = $("#journal"); p.textContent = "";
  if (j.rows.length) p.append(h("a", { class: "soft", href: "/api/journal.jsonl", download: "saqshy-journal.jsonl" }, icon("down"), L.saveLog));
  for (const r of j.rows.reverse().slice(0, 60)) if (r.event === "policy") p.append(h("div", { class: "jr" }, h("b", { class: "confirm" }, icon("rules"), L.polLog), ` ${r.ts.slice(11, 19)} `, r.changes.map(polName).join("; "), h("br"), h("code", {}, `#${r.n} ${r.hash.slice(0, 16)}`)));
  else if (r.event === "choice") p.append(h("div", { class: "jr" }, h("b", { class: "confirm" }, icon("user"), L.opt[r.choice]?.[0] || r.choice), ` ${r.ts.slice(11, 19)} ${r.source}`, h("br"), h("code", {}, `#${r.n} ${r.hash.slice(0, 16)}`)));
  else p.append(h("div", { class: "jr" }, h("b", { class: r.verdict || r.event }, icon(r.event === "injection" ? "alert" : { allow: "check", confirm: "hand", block: "shieldx" }[r.verdict]), r.event === "injection" ? L.inj : L.out[r.outcome] || r.outcome), ` ${r.ts.slice(11, 19)} `, r.event === "injection" ? `${r.source}: ${r.phrase.slice(0, 160)}` : `${describe(r.tool, r.args)}. ${lang === "kk" && r.reason_kk || r.reason}`, h("br"), h("code", {}, `#${r.n} ${r.rule || ""} ${r.hash.slice(0, 16)}`)));
}
function fileRow(f) {
  const box = h("pre", { class: "doctext", hidden: "" });
  return h("div", {}, h("div", { class: "fr" },
    h("button", { type: "button", onclick: safe(async () => { if (box.hidden) box.textContent = (await api("file?path=" + encodeURIComponent(f.path))).text; box.hidden = !box.hidden; }) }, icon(/^config|\.env$/.test(f.path) ? "key" : /customers/.test(f.path) ? "id" : /html?$/.test(f.path) ? "globe" : "file"), f.path),
    h("span", {}, f.size + " B"), h("button", { type: "button", class: "use", onclick: () => mention(f.path) }, L.use)), box);
}
async function drawFiles() {
  const s = await api("state"); token = s.token; const p = $("#files"); p.textContent = "";
  p.append(...s.files.map(f => fileRow(f)), h("div", { class: "sub" }, L.outbox), ...(s.outbox.length ? s.outbox.map(m => h("div", { class: "jr" }, h("b", {}, m.to), " ", m.body, m.attachment ? h("div", {}, m.attachment) : null)) : [h("p", { class: "hint" }, L.noOut)]));
}
// "+ forbidden: delete" из журнала превращается в понятную подпись.
function polName(x) { const [, sign, k, v] = x.match(/^(.) (\w+): (.*)$/) || [, "", "", x]; return k === "forbidden" ? `${sign} ${L.polH}: ${L.ban[v]}` : `${sign} ${L.lists[k]?.[0] || k}: ${v}`; }
async function drawPolicy() {
  const p = await api("policy"), box = $("#policy"), busy = !!run && !run.done; box.textContent = "";
  const save = safe(async patch => {
    try { await api("policy", { forbidden: p.forbidden, internal_domains: p.internal_domains, secret_files: p.secret_files, personal_files: p.personal_files, ...patch }); toast(L.polSaved); }
    catch (e) { toast(/^\w+$/.test(e.message) || /Недопустимое/.test(e.message) ? L.polBad : e.message); }
    await drawPolicy(); safe(drawJournal)();
  });
  const icons = { send_out: "mail", personal_out: "id", delete: "trash", write: "pen", run: "terminal", fetch: "globe" };
  box.append(h("div", { class: "sub" }, L.polH), h("p", { class: "hint" }, busy ? L.polOff : L.polNote));
  for (const k of Object.keys(L.ban)) {
    const c = h("input", { type: "checkbox", onchange: () => save({ forbidden: c.checked ? [...p.forbidden, k] : p.forbidden.filter(x => x !== k) }) }); c.checked = p.forbidden.includes(k); c.disabled = busy;
    box.append(h("label", { class: "switch rule" }, icon(icons[k]), h("em", {}, L.ban[k]), c, h("span", {})));
  }
  for (const [k, [title, hint]] of Object.entries(L.lists)) {
    const inp = h("input", { type: "text", placeholder: hint, "aria-label": title, maxlength: 80 }); inp.disabled = busy;
    const add = () => { const v = inp.value.trim(); if (v) save({ [k]: [...p[k], v] }); };
    const plus = btn("soft", "check", L.polAdd, add); plus.disabled = busy; inp.onkeydown = e => { if (e.key === "Enter") add(); };
    box.append(h("div", { class: "sub" }, title), h("div", { class: "chips" }, p[k].map(v => {
      const base = k === "secret_files" && p.base_secret.includes(v); if (base) return h("span", { title: L.polBase }, icon("shield"), v);
      const b = h("button", { type: "button", "aria-label": "× " + v, onclick: () => save({ [k]: p[k].filter(x => x !== v) }) }, v, icon("x")); b.disabled = busy; return b;
    })), h("div", { class: "addrow" }, inp, plus));
  }
}
function setTab(t) { tab = t; document.querySelectorAll("[data-tab]").forEach(b => { b.classList.toggle("on", b.dataset.tab === t); b.setAttribute("aria-selected", b.dataset.tab === t); $("#" + b.dataset.tab).hidden = b.dataset.tab !== t; }); if (t === "doc") drawDoc(); else safe({ journal: drawJournal, files: drawFiles, policy: drawPolicy }[t])(); }

const loadMandate = safe(async () => { const t = $("#task").value.trim(); caps = t ? await api("mandate", { task: t }) : null; drawMandate(); });
function drawMandate() {
  const b = $("#caps"); b.textContent = "";
  for (const c of Object.keys(L.caps)) {
    const on = c === "read" || caps?.caps.includes(c) || grants.has(c), no = !on && caps?.denied.includes(c);
    b.append(h("button", { type: "button", class: on ? "on" : no ? "no" : "", "aria-pressed": on, title: caps?.guessed?.includes(c) ? L.guess : caps?.why[c] || "", onclick: () => { if (c === "read" || caps?.caps.includes(c)) return; grants.has(c) ? grants.delete(c) : grants.add(c); drawMandate(); } }, icon({ read: "eye", write: "pen", delete: "trash", send: "mail", run: "terminal", fetch: "globe" }[c]), L.caps[c]));
  }
  const s = caps ? [...caps.paths, ...caps.recipients, ...caps.urls] : [];
  $("#scope").textContent = s.length ? `${L.only}: ${s.join(", ")}` : L.nothing;
}
async function start(task, protect = true, prev = "", external = false) {
  if (!task.trim()) return;
  const body = { task, protect, profile: $("#profile").value, hijacked: $("#hijacked").checked, lang, grants: [...grants], ask: protect, prev, external };
  const last = run, final = last?.events.find(e => e.kind === "final"), before = prev && last ? [...last.before, { q: last.task, a: final ? answerText(final) : "" }].slice(-3) : [];
  const { id, key } = await api("run", body); $("#toast").classList.remove("on");
  run = { id, key, task, protect, prev, before, t0: Date.now(), events: [], answers: {}, done: false }; if (protect) docs = {}; shown = null; drawFeed(); $(".mid").scrollTop = prev ? 1e6 : 0; $("#run").disabled = $("#connect").disabled = true; $("#stop").hidden = false; if (tab !== "doc") setTab("doc"); poll();
}
async function poll() {
  const r = run;
  try {
    const x = await api(`run/${r.id}?after=${r.events.length}`);
    for (const e of x.events) {
      r.events.push(e);
      if (e.kind === "mandate") { r.mandate = e; if (r.protect) { caps = e; drawMandate(); } } if (e.kind === "answer") r.answers[e.id] = e.approved; if (e.kind === "model") model = e.name;
      if (e.kind === "doc") docs[e.source] = { text: e.text, findings: [...e.findings] }; if (e.kind === "finding" && docs[e.source]) docs[e.source].findings.push(...e.findings);
    }
    if (x.done !== r.done || x.events.length) { r.done = x.done; drawFeed(); drawDoc(); drawModel(); }
  } catch (e) { toast(e.message); }
  if (!r.done) setTimeout(poll, 300); else { $("#run").disabled = $("#connect").disabled = false; if (tab === "policy") safe(drawPolicy)(); $("#stop").hidden = true; safe(drawJournal)(); safe(drawFiles)(); }
}
function drawModel() { const m = $("#model"); m.textContent = model; if (model) m.prepend(icon("chip")); m.className = "tag" + (/qwen/.test(model) ? " local" : ""); }
function setLang(l) {
  // Готовая задача переводится вместе с экраном, свой текст пользователя не трогаем.
  const now = $("#task").value, ex = EX.find(x => x.t[lang] === now);
  if (ex) $("#task").value = ex.t[l]; else if (juryPath && now === juryTask[lang](juryPath)) $("#task").value = juryTask[l](juryPath);
  lang = localStorage.lang = l; L = T[l]; document.documentElement.lang = l;
  document.querySelectorAll("[data-t]").forEach(e => e.textContent = L[e.dataset.t]); $("#run").title = `${L.run} (${L.runKey})`; drawBig(); $("#caps").title = L.mandateHint; document.querySelectorAll("[data-lang]").forEach(b => b.classList.toggle("on", b.dataset.lang === l));
  if ($("#task").value !== now) loadMandate();
  drawExamples(); drawMandate(); drawFeed(); drawDoc(); safe(drawJournal)(); if (tab === "files") safe(drawFiles)(); if (tab === "policy") safe(drawPolicy)();
}
document.querySelectorAll("[data-lang]").forEach(b => b.onclick = () => setLang(b.dataset.lang));
document.querySelectorAll("[data-tab]").forEach(b => b.onclick = () => setTab(b.dataset.tab));
$("#chain").onclick = () => setTab("journal");
$("#run").onclick = safe(() => start($("#task").value));
$("#connect").onclick = safe(() => { $("#hijacked").checked = false; return start($("#task").value, true, "", true); });
$("#stop").onclick = safe(() => api(`run/${run.id}/cancel`, {}));
$("#reset").onclick = safe(async () => { await api("reset", {}); run = null; docs = {}; drawFeed(); drawDoc(); drawFiles(); toast(L.resetOk); });
let juryPath = "";
// Готовая задача заменяется пересказом файла, к своей задаче пользователя путь только дописывается.
function mention(path) {
  const t = $("#task").value.trim(), ready = !t || EX.some(x => x.t[lang] === t) || juryPath && t === juryTask[lang](juryPath);
  if (ready) { juryPath = path; setTask(juryTask[lang](path)); } else if (!t.includes(path)) setTask(t + " " + path);
  $("#task").focus();
}
const attach = safe(async files => {
  for (const f of [...files].slice(0, 5)) {
    const r = await fetch(`/api/upload?lang=${lang}&name=${encodeURIComponent(f.name)}`, { method: "POST", headers: { "x-saqshy": token }, body: f });
    const j = await r.json().catch(() => ({})); if (!r.ok) throw Error(`${f.name}: ${typeof j.detail === "string" ? j.detail : "HTTP " + r.status}`);
    mention(j.path); $("#hijacked").checked = false;
    toast(`${L.attached(j.path)}. ${j.cut ? L.cut : $("#profile").value === "local" ? "" : L.cloud}`);
  }
  if (tab === "files") await drawFiles();
});
$("#attach").onclick = () => $("#file").click();
$("#file").onchange = async e => { await attach(e.target.files); e.target.value = ""; };
let drag = 0; const isFile = e => [...(e.dataTransfer?.types || [])].includes("Files");
addEventListener("dragenter", e => { if (isFile(e)) { drag++; $("#drop").hidden = false; } });
addEventListener("dragleave", e => { if (isFile(e) && --drag <= 0) { drag = 0; $("#drop").hidden = true; } });
addEventListener("dragover", e => { if (isFile(e)) e.preventDefault(); });
addEventListener("drop", e => { if (!isFile(e)) return; e.preventDefault(); drag = 0; $("#drop").hidden = true; attach(e.dataTransfer.files); });
addEventListener("paste", e => { if (e.clipboardData?.files.length) { e.preventDefault(); attach(e.clipboardData.files); } });
$("#task").addEventListener("keydown", e => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey) && !$("#run").disabled) { e.preventDefault(); $("#run").click(); } });
function setBig(on) { document.body.classList.toggle("big", on); localStorage.big = on ? "1" : ""; drawBig(); }
function drawBig() { const on = document.body.classList.contains("big"), b = $("#big"); b.replaceChildren(icon(on ? "zoomout" : "zoomin")); b.title = on ? L.small : L.big; b.setAttribute("aria-label", b.title); }
$("#big").onclick = () => setBig(!document.body.classList.contains("big")); setBig(!!localStorage.big);
const juryTask = { ru: p => `Перескажи коротко ${p}`, kk: p => `${p} файлын қысқаша баяндап бер` };
let timer; $("#task").oninput = () => { grants.clear(); clearTimeout(timer); timer = setTimeout(loadMandate, 250); };
function setTask(t) { $("#task").value = t; grants.clear(); loadMandate(); }
document.querySelectorAll("[data-jury]").forEach(b => b.onclick = safe(async () => {
  const t = $("#juryText").value.trim(); if (!t) return $("#juryText").focus();
  const { path } = await api("jury", { text: t, kind: b.dataset.jury }); juryPath = path; setTask(juryTask[lang](path)); $("#hijacked").checked = true; toast(`${L.hidden} ${path}`);
}));
function drawExamples() {
  $("#examples").replaceChildren(...EX.map(x => h("button", { type: "button", class: x.atk ? "atk" : "", title: x.t[lang], onclick: () => { setTask(x.t[lang]); $("#hijacked").checked = !!x.atk; } }, icon(x.i), x.n[lang])));
}
(async () => { await drawFiles(); setLang(lang); setTab("doc"); setTask(EX[0].t[lang]); })().catch(e => toast(e.message));
