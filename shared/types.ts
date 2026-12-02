import type { RaidConfig, RaidDifficulty, RaidKind, RaidRole, RaidSeatStats, RaidState } from './raid';
import type { DuelSeatStats, DuelState, DuelTeam, DuelTok } from './duel';
import type { CrossCard, CrossJudge, CrossLevel, Trinomial } from './cross';
import type { CrossFocusId } from './game-focus';
export type Role = 'teacher' | 'student';
export interface User {
  id: string;
  role: Role;
  name: string;
  classId?: string;
  seat?: number;
}

/** 評量規準：每個向度有配分與分級描述，AI 與教師都依此批改。 */
export interface RubricLevel {
  score: number;
  description: string;
}
export interface RubricCriterion {
  id: string;
  label: string;
  points: number;
  levels: RubricLevel[];
}
export interface Rubric {
  criteria: RubricCriterion[];
  /** 參考解答；公布結果前不會送給學生。 */
  reference?: string;
  /** 給批改者的額外提醒，例如可接受的替代解法。 */
  graderNotes?: string;
}

export type ActivityType =
  | 'single'
  | 'multiple'
  | 'scale'
  | 'short'
  | 'numeric'
  | 'canvas'
  | 'manipulate'
  | 'make';

export interface Activity {
  id: string;
  type: ActivityType;
  prompt: string;
  options?: string[];
  correct?: number[];
  min?: number;
  max?: number;
  minLabel?: string;
  maxLabel?: string;
  explanation?: string;
  sensitive?: boolean;
  aiAllowed?: boolean;
  /** numeric：標準答案（可寫分數或算式，例如 "3/4"、"1681"、"2√3"）。 */
  answer?: string;
  /**
   * numeric：同類型換數字的小題（1–3 題），學生一次作答、逐題判定。
   * 設定 items 時不需要頂層 answer。
   */
  items?: NumericItem[];
  /** numeric：'simplest-radical' 表示答案須化成最簡根式（數值相同但未化簡判錯並說明）。 */
  form?: 'simplest-radical';
  /** make（根式湊數挑戰）：數字卡（3–5 張，例如 "√2"、"3"）與目標數（例如 "6"、"5√3"）。學生每張卡用一次，加上四則與括號湊出目標。 */
  cards?: string[];
  target?: string;
  tolerance?: number;
  unit?: string;
  /** manipulate：以互動變數判斷正確的運算式，例如 "a==4 && b==3"。 */
  check?: string;
  /** manipulate：提交時要記錄的互動變數；省略時記錄全部參數與點座標。 */
  record?: string[];
  /** short／canvas：評量規準；numeric 設了 photoWork 時是拍照作答的會考評分（0–3 分）。 */
  rubric?: Rubric;
  /**
   * numeric：也可以拍照交計算過程（AI 依辨識稿批改）。學生可以直接送答案，或拍課本上的計算過程。
   * items：照片要批改的小題（課本原題，從 0 起算）；省略表示全部小題。
   */
  photoWork?: { items?: number[] };
  /** canvas：畫布底圖。 */
  canvas?: 'blank' | 'grid' | 'axes' | 'dots';
  /** canvas：是否允許拍照上傳作答（預設允許）。 */
  allowPhoto?: boolean;
  /**
   * numeric：補救練習（第 1、2、3 輪各一題）。全班作答後，老師把練習派給答錯的同學；
   * 每輪限時、答錯或逾時自動換下一輪。題目格式（form、unit、tolerance）沿用這一題。
   */
  practice?: PracticeQuestion[];
}
export interface PracticeQuestion {
  prompt: string;
  answer: string;
  explanation?: string;
  tolerance?: number;
}

/** 可操作視覺化：以數學座標描述圖形，滑桿、拖曳點與步驟揭示都會即時重算。 */
export type Expr = string | number;
export interface InteractiveParam {
  id: string;
  label?: string;
  kind?: 'slider' | 'toggle';
  min?: number;
  max?: number;
  step?: number;
  value: number;
  unit?: string;
}
export interface InteractivePoint {
  id: string;
  label?: string;
  x: number;
  y: number;
  /** 拖曳時的格點間距，0 表示連續。 */
  snap?: number;
  /** 'x'：只能水平移動；'y'：只能垂直移動。 */
  lock?: 'x' | 'y';
  minX?: number;
  maxX?: number;
  minY?: number;
  maxY?: number;
  color?: string;
}
export type ShapeType =
  | 'function'
  | 'segment'
  | 'line'
  | 'polygon'
  | 'circle'
  | 'rect'
  | 'text'
  | 'point'
  | 'angle'
  | 'brace';
export interface InteractiveShape {
  type: ShapeType;
  /** function：y = expr(x)。 */
  expr?: string;
  domain?: [Expr, Expr];
  /** segment／line／polygon／angle 的頂點。 */
  points?: [Expr, Expr][];
  x?: Expr;
  y?: Expr;
  w?: Expr;
  h?: Expr;
  r?: Expr;
  /** text：可用 {運算式} 插入即時數值，例如 "面積 = {a*b}"。 */
  text?: string;
  color?: string;
  fill?: string;
  dash?: boolean;
  width?: number;
  size?: number;
  /** 運算式為假時隱藏。 */
  show?: string;
  /** 步驟揭示：step 變數 ≥ 此值才顯示。 */
  step?: number;
  /**
   * 步驟聚焦：列出的步驟中此圖形發光、其餘圖形反暗。
   * 省略時，圖形在「自己出現的那一步」（step）發光。
   */
  focus?: number[];
  /** 可點擊切換的圖形會設定此 toggle 參數。 */
  toggle?: string;
}
export interface Interactive {
  view: {
    xMin: number;
    xMax: number;
    yMin: number;
    yMax: number;
    grid?: number;
    axes?: boolean;
    /** 'equal' 讓 x、y 單位長相同（幾何圖形必用）。 */
    aspect?: 'equal' | 'fill';
  };
  params?: InteractiveParam[];
  points?: InteractivePoint[];
  shapes: InteractiveShape[];
  readouts?: { label: string; expr: string; digits?: number }[];
  /** 步驟揭示的說明文字；變數 step 從 0 開始。 */
  steps?: string[];
  caption?: string;
  /** 只由伺服器設定：學生端在老師「公布結果」前，解題步驟只留第 1 步（題目）。 */
  locked?: boolean;
}

export interface NumericItem {
  prompt: string;
  answer: string;
  tolerance?: number;
}
/** 課本截圖（只截最重要的部分）；檔案放在 public/lesson-assets/，登入後才能讀取。 */
export interface Figure {
  src: string;
  alt: string;
  caption?: string;
}
/**
 * 動畫片段：靜音 mp4＋封面圖，放在 public/lesson-assets/，檔名以 anim- 開頭。
 * 頁面有 IRS 時，學生端要等老師「公布結果」才解鎖（動畫通常演示答案）；reveal: 'always' 則一律可看。
 */
export interface Animation {
  src: string;
  poster?: string;
  caption: string;
  seconds?: number;
  reveal?: 'after-results' | 'always';
  /** 只由伺服器設定：學生端尚未解鎖時，src／poster 會被移除。 */
  locked?: boolean;
}
/** YouTube 影片：只在老師端顯示縮圖，點了在對話框裡播放（youtube-nocookie）。vertical 是直式 Shorts。 */
export interface SlideVideo {
  youtube: string;
  title: string;
  vertical?: boolean;
  start?: number;
}
export interface Slide {
  id: string;
  title: string;
  /** 課後檢核・PK 戰頁（每堂課最後一頁）：投影片區是對戰／測驗畫面，右側是派題與配對。 */
  quizPage?: boolean;
  /** 單元總測驗頁（有魔王戰的那一堂，放在魔王戰前面）：玩法同課後檢核・PK 戰，題目從整個單元各堂的課後檢核題庫抽 12 題。 */
  unitQuizPage?: boolean;
  /** 魔王戰頁（一節的最後一堂課才有）：投影片區是戰場，右側是開戰設定。 */
  raidPage?: boolean;
  /** 步驟格鬥頁（根式運算步驟練習）：投影片區是紅藍兩隊的戰況，右側是開戰設定。 */
  duelPage?: boolean;
  /** 十字交乘對戰頁：右側直接打開全班連線對戰的開始設定，重點預設為 focus（a1／a-not-1／gcf／mix）。 */
  crossPage?: { focus: 'a1' | 'a-not-1' | 'gcf' | 'mix' };
  eyebrow?: string;
  body: string;
  bullets?: string[];
  /** 本頁的認知設計標記，例如「提取練習」「工作範例」。 */
  phase?: string;
  visual?: 'balance' | 'steps' | 'cards' | 'bars';
  interactive?: Interactive;
  figures?: Figure[];
  /** 整頁簡報圖：唯一一張 figure 填滿投影片區（不加「課本」標籤），標題只留給頁碼點與備註，不另外顯示。 */
  fullSlide?: boolean;
  animation?: Animation;
  videos?: SlideVideo[];
  activity?: Activity;
  notes?: string;
  source?: string;
  customHtml?: string;
  /**
   * 只由伺服器設定（學生端）：老師還沒翻到的頁。只留 id，title／body 是空字串，
   * 其餘欄位（截圖、互動、動畫、活動…）都不送；教材裡寫了也會被驗證拿掉。
   */
  pending?: true;
}
export interface Lesson {
  schemaVersion: 1;
  id: string;
  title: string;
  description: string;
  subject: string;
  duration: number;
  objectives: string[];
  slides: Slide[];
  updatedAt?: string;
  /** 課後形成性評量題庫（10 個題位 × 3 題換數字）；學生端看不到。 */
  quiz?: QuizBank;
  /** 單元總測驗：同一單元各堂課的課程 ID（依上課順序，含這一堂）。只有題庫來源，不含題目；開測驗時伺服器才抽題。 */
  unitQuiz?: UnitQuiz;
}
export interface UnitQuiz {
  title: string;
  lessons: string[];
}
/** 課後形成性評量題庫：每個題位有 3 題同類型換數字的四選一題目。 */
export interface QuizBank {
  title: string;
  source?: string;
  slots: QuizSlot[];
}
export interface QuizSlot {
  id: string;
  topic: string;
  variants: QuizItem[];
}
export interface QuizItem {
  stem: string;
  /** 幾何題的附圖（SVG 文字，出題程式依同一組數字畫出）；學生端以圖片顯示。 */
  figure?: string;
  options: string[];
  /** 正確選項（原始順序，從 0 起算）。 */
  answer: number;
  explanation?: string;
}
/** 魔王戰的一題（四選一，第 answer 個是正確答案）。 */
export interface RaidItem extends QuizItem {
  id: string;
  topic: string;
  /** 分析題：3 分鐘提示（關鍵概念，不含答案；護盾撐 3 分鐘後學生看得到）。 */
  hint?: string;
  /** 分析題「判斷＋理由」：第二段選理由，兩段都對才算對（answer 是原始順序）。 */
  reason?: { options: string[]; answer: number };
}
/** 魔王戰題庫：一節（例如 2-2）合起來的三類題目；只在伺服器，不進課程、不送到學生端。 */
export interface RaidBank {
  hostLesson: string;
  title: string;
  section?: string;
  source?: string;
  /** analysis（分析題）可以是空的：只有困難魔王會出，有分析題才有護盾。 */
  pools: Record<RaidKind, RaidItem[]>;
}
/** 一場魔王戰。 */
export interface RaidRun {
  id: string;
  difficulty: RaidDifficulty;
  /** 開戰時間（建立後 3 秒倒數）。 */
  startedAt: number;
  seconds: number;
  endedAt?: number;
  config: RaidConfig;
  /** 開戰時每個座號之前的個人最佳（答對題數）。 */
  prevBest?: Record<string, number>;
}
/** 一位同學在這一場：角色、目前的題目、答錯鎖住到什麼時候、做過的題目。 */
export interface RaidSeat {
  role?: RaidRole;
  /** rorder：分析題「理由」的選項顯示順序。 */
  /** round：分析題抽到時的輪次（RaidState.round），開新護盾後就過期。 */
  cur?: { kind: RaidKind; id: string; order: number[]; at: number; rorder?: number[]; round?: number };
  lockUntil?: number;
  /** 分析題答錯：到這個時間前不能再抽分析題（其他題照常）。 */
  analysisLockUntil?: number;
  /** 這一場的個人目標（答對幾題）。 */
  goal?: number;
  /** 上一次「換一題」的時間與總共換了幾次。 */
  skipAt?: number;
  skips?: number;
  used: Partial<Record<RaidKind, string[]>>;
}
export interface RaidResult {
  seat: number;
  score: number;
  level: number;
  title: string;
  badges: string[];
  stats: RaidSeatStats;
  /** 答對題數、這一場的目標、之前的個人最佳。 */
  correct: number;
  goal?: number;
  prevBest?: number;
}
export interface RaidView {
  run: RaidRun;
  title: string;
  /** 伺服器時間的戰況；學生端的 stats 只有自己的。 */
  state: RaidState;
  /** 每個座號選的角色（出招動畫依角色）。 */
  roles?: Record<string, RaidRole>;
  /** 各類題目的題數。 */
  pools: Record<RaidKind, number>;
  mine?: {
    role?: RaidRole;
    /** 分析題：reason＝理由選項（判斷＋理由）、hint＝3 分鐘提示、taken＝這題剛被同學解出（換一題）。 */
    question?: { kind: RaidKind; id: string; topic: string; stem: string; figure?: string; options: string[]; reason?: string[]; hint?: string; taken?: boolean };
    lockUntil?: number;
    analysisLockUntil?: number;
    skipAt?: number;
    goal?: number;
    prevBest?: number;
  };
  /** 正在算應用題（大招）的座號。 */
  charging?: number[];
  /** 只給老師：每個座號按了幾次「換一題」。 */
  skips?: Record<string, number>;
  /** 結束後：老師拿到全班，學生只拿到自己的。 */
  results?: RaidResult[];
}
/** 抽好的一份卷子：每個題位抽到第幾題，以及選項的顯示順序（order[顯示位置]＝原始選項）。 */
export interface QuizPaper {
  picks: { variant: number; order: number[] }[];
}
/** PK 一組：b＝0 表示和電腦對戰。 */
export interface PkMatch {
  id: string;
  a: number;
  b: number;
}
/** 一次全班測驗或一場 PK（同一份卷子；PK 時所有組與觀眾都用這一份）。 */
export interface QuizRun {
  id: string;
  /** class：全班測驗；pk：PK 戰；review：錯題練習（每人只做自己錯的題型，換數字）；spaced：間隔複習（上一課錯最多的題型）。 */
  mode: 'class' | 'pk' | 'review' | 'spaced';
  paper: QuizPaper;
  /** 間隔複習：題目來自上一課，題庫另外存在這一次（只在伺服器；送給師生的畫面會拿掉）。 */
  bank?: QuizBank;
  /** 間隔複習：上一課的名稱。 */
  from?: string;
  /** 單元總測驗（class 或 pk）：題庫是開測驗時從單元各堂抽出的 12 題，存在 bank。 */
  unit?: boolean;
  /** 錯題練習：每個人自己的卷子（picks 依題位、slots 是要做的題位）。 */
  personal?: Record<string, { picks: QuizPaper['picks']; slots: number[] }>;
  /** 開始作答的時間（PK 有 3 秒倒數，所以比建立時間晚）。 */
  startedAt: number;
  seconds: number;
  endedAt?: number;
  matches?: PkMatch[];
}
/** 學生看得到的測驗資訊：只有模式、時間與配對。卷子（選項順序對應）、題庫都留在伺服器。 */
export type StudentQuizRun = Omit<QuizRun, 'paper' | 'bank' | 'personal'>;
/** 送到前端的測驗資訊：老師另外有卷子與每人的卷子；題庫師生都不送。 */
export type ViewQuizRun = StudentQuizRun & Partial<Pick<QuizRun, 'paper' | 'personal'>>;
/** 一位同學在一次測驗的作答：answers 存原始選項，times 是從開始算起的毫秒。 */
export interface QuizSheet {
  answers: (number | null)[];
  times: (number | null)[];
  /** 交卷（全部答完）的時間，從開始算起的毫秒。 */
  done?: number;
  /** 信心下注（全班測驗）：1＝有把握、0＝不太確定。 */
  conf?: (number | null)[];
}
/** 學生、大螢幕看到的成績摘要（只有題數，不含答案）。 */
export interface QuizScore {
  answered: number;
  correct: number;
  /** 用時（毫秒）：交卷時間；時間到還沒交卷就是整段時間；還在作答就是 null。 */
  timeMs: number | null;
  finished: boolean;
}
/** PK 配對區：已配好的組，以及等待對手的那一位。 */
export interface PkLobby {
  pairs: [number, number][];
  waiting: number | null;
  /** 開放搶答上場。 */
  buzz: boolean;
  /** 單元總測驗的 PK 配對（開始對戰時用單元題庫）。 */
  unit?: boolean;
}
export interface QuizView {
  run: ViewQuizRun;
  title: string;
  questions: {
    /** 題位（從 0 起算）；作答時送這個。錯題練習只列自己的題位。 */
    slot: number;
    topic: string;
    stem: string;
    figure?: string;
    /** 顯示順序的選項。 */
    options: string[];
    /** 正確選項的顯示位置：老師都有；學生在 PK 答過的題、全班測驗結束後才有。 */
    answer?: number;
    explanation?: string;
  }[];
  /** 自己的作答（顯示位置）。 */
  mine?: { answers: (number | null)[]; correct: (boolean | null)[]; done?: number; conf?: (number | null)[] };
  /** 全班測驗：上一次全班測驗的成績（老師拿到全班，學生只拿到自己的）。 */
  prev?: Record<string, { correct: number; total: number }>;
  /** 老師：全班測驗結束後每個人的信心下注分數。 */
  bets?: Record<string, number>;
  /** 每位同學的成績摘要（座號 → 摘要；0＝電腦）。學生只在 PK 時看得到。 */
  scores: Record<string, QuizScore>;
  /** 老師：每一題每個選項（顯示位置）有幾人選。 */
  picks?: number[][];
  /** 電腦對手的作答時間表（各裝置自己算即時進度）。 */
  bot?: { correct: boolean[]; times: number[] };
  /** 老師：每位同學每個題位的對錯（大螢幕的每題 ✓／✗，不含答案）。 */
  detail?: Record<string, (boolean | null)[]>;
}
/** 老師：這堂課所有測驗、PK、錯題練習累計的錯題與 PK 戰績。 */
export interface QuizRecord {
  topics: string[];
  /** 座號 → 目前還錯的題位（最近一次做那個題型是錯的或沒作答）。 */
  wrong: Record<string, number[]>;
  /** PK 戰績：座號 → 勝、負、平手。 */
  standings: Record<string, { win: number; lose: number; draw: number }>;
  runs: number;
}
export interface Classroom {
  id: string;
  name: string;
  code: string;
  seats: number;
  createdAt: string;
  /** 學生登入是否需要個人識別碼。預設 false（測試階段）：只要班級代碼＋座號。 */
  requireCode?: boolean;
}
export interface Credential {
  seat: number;
  code: string;
}
export interface CanvasAnswer {
  text?: string;
  imageId?: string;
  /** 'draw'：手寫畫布；'photo'：拍照上傳（可再加註）。 */
  source?: 'draw' | 'photo';
  /** 拍照作答：學生確認（可修改）後的辨識稿，快速批改依這份文字給分。 */
  work?: string;
  /** 拍照作答：AI 原始辨識結果（和 work 不同表示學生改過，老師端會標示）。 */
  ocr?: string;
  /** 從備份還原的作答：原本有照片，但照片不在備份裡（不指向任何照片）。 */
  imageLost?: true;
}
export interface ManipulateAnswer {
  vars: Record<string, number>;
}
export type AnswerValue = string | string[] | number | number[] | CanvasAnswer | ManipulateAnswer;
export interface Answer {
  id: string;
  submissionId: string;
  userId: string;
  seat: number;
  activityId: string;
  value: AnswerValue;
  submittedAt: string;
  /** numeric／manipulate 由伺服器即時判定。 */
  correct?: boolean;
  /** numeric 多小題：逐題對錯。 */
  itemsCorrect?: boolean[];
  /** 判定說明，例如「數值正確，但還沒化成最簡根式」。 */
  note?: string;
}
export type AnnotationMark =
  | 'check'
  | 'cross'
  | 'circle'
  | 'underline'
  | 'note'
  | 'question'
  | 'arrow';
/**
 * 紅筆批註：座標一律為 0–1 相對值（以作答圖片左上角為原點）。
 * 只以向量疊圖呈現，永遠不改動學生原圖。
 */
export interface Annotation {
  mark: AnnotationMark;
  /** check／cross／note／question 的位置；circle 的左上角；underline／arrow 的起點。 */
  x: number;
  y: number;
  /** circle 的右下角；underline／arrow 的終點。 */
  x2?: number;
  y2?: number;
  text: string;
}
/** 辨識稿上的批註：line 從 1 起算；quote 是這一行裡出錯的那一段（省略就圈整行）；missing 表示這一行之後少了步驟。 */
export interface TextMark {
  line: number;
  kind: 'error' | 'ok' | 'missing';
  quote?: string;
  note?: string;
}
export interface Grade {
  answerId: string;
  activityId: string;
  seat: number;
  mode: 'mock' | 'live' | 'teacher';
  /**
   * 批改層級：'verdict' 第 1 層，只判斷對錯（預設，快又省）；
   * 'full' 第 2 層，依規準逐項給分並加紅筆批註。
   */
  depth?: 'verdict' | 'full';
  /** 'text'：快速批改，只看學生確認過的辨識稿（不看圖、不畫紅筆）。 */
  basis?: 'text' | 'image';
  /** 拍照交的數值題：AI 從辨識稿讀到的每一小題最後答案（依 photoWork.items 的順序），伺服器再判定對錯。 */
  finals?: string[];
  /** 快速批改：在辨識稿上的批註（第幾行、哪一段），畫面上把錯的地方圈起來。 */
  marks?: TextMark[];
  /** 第 1 層的對錯判定；第 2 層以滿分視為答對。 */
  correct?: boolean;
  scores: { criterionId: string; score: number; comment: string }[];
  total: number;
  max: number;
  feedback: string;
  annotations: Annotation[];
  /** AI 逐行轉寫的學生手寫內容，供師生核對 AI 有沒有讀錯字。 */
  transcript?: string;
  /** 0–1；多次投票的一致率 × 模型自評信心。 */
  confidence?: number;
  /** 各次投票的總分。 */
  votes?: number[];
  needsReview?: boolean;
  gradedAt: string;
  released: boolean;
}
export interface Point {
  x: number;
  y: number;
}
export interface Stroke {
  id: string;
  color: string;
  width: number;
  points: Point[];
}
export interface Session {
  /** 目前（或剛結束）的形成性評量／PK。 */
  quiz?: QuizRun | null;
  /** PK 配對中。 */
  pkLobby?: PkLobby | null;
  /** 目前（或剛結束）的魔王戰。 */
  raid?: RaidRun | null;
  /** 目前（或剛結束）的步驟格鬥。 */
  duel?: DuelRun | null;
  /** 目前（或剛結束）的十字交乘對戰（只有設定與分隊，題目與答案只在伺服器）。 */
  cross?: CrossRun | null;
  id: string;
  classId: string;
  className: string;
  lessonId: string;
  title: string;
  createdAt: string;
  ended: boolean;
  /** 結束時間（毫秒時間戳）；結束超過 1 小時的課堂會封存，不在每次讀取時載入。 */
  endedAt?: number;
  slideIndex: number;
  /**
   * 這堂課老師翻到過的最大頁碼（換頁時更新，只增不減；老師往回翻也不收回）。
   * 學生只拿得到 0..maxSlide 的頁，後面的頁是 `pending` 佔位，課本截圖、動畫、自訂 HTML 也回 403。
   * 舊場次沒有這個欄位時以 slideIndex 為準。
   */
  maxSlide?: number;
  activityOpen: boolean;
  resultsVisible: boolean;
  followTeacher: boolean;
  buzzOpen: boolean;
  buzzWinner: { seat: number; at: string } | null;
  drawnSeat: number | null;
  drawnSeats: number[];
  drawFilter?: 'all' | 'unanswered' | 'correct' | 'incorrect';
  revision: number;
  /**
   * 每一種可以被收起的活動各自的「開了第幾次」（搶答、PK 配對、PK 搶答上場、彈幕、公布結果、派發拍照題），
   * 遊戲區開魔王戰用來比對「老師確認時看到的是不是同一輪」。
   */
  rounds?: Partial<Record<'buzz' | 'pk' | 'pkBuzz' | 'danmaku' | 'results' | 'photo', number>>;
  /** 每個活動的批改發回了幾次（整批或單份）：遊戲區開戰的指紋用。 */
  releaseRev?: Record<string, number>;
  /** 公布結果、派發拍照題時在第幾頁。 */
  resultsSlide?: number;
  photoSlide?: number;
  /** 老師按「派發拍照題」後，可拍照的數值題才出現拍照交計算過程（換頁收回）。 */
  photoOpen?: boolean;
  /** 這一次開放作答的時間（毫秒時間戳）：彈幕的「每題 3 則」從這裡重新計算。 */
  activityOpenedAt?: number;
  /** 開放作答的截止時間（毫秒時間戳）；null／省略表示不限時。時間到就鎖住作答。 */
  activityDeadline?: number | null;
  /** 補救練習進行中（只在老師目前這一頁）。 */
  practice?: PracticeRun | null;
  /** 彈幕開放中：學生可以送出短訊息，在老師的畫面由右至左飛過。 */
  danmakuOpen?: boolean;
  /** 老師按「清除彈幕」的時間：畫面上正在飛的彈幕一起清掉。 */
  danmakuClearedAt?: number;
}
/** 彈幕：匿名時畫面上不顯示座號（老師的紀錄看得到）。 */
export interface Danmaku {
  id: string;
  seat: number;
  text: string;
  anon: boolean;
  at: number;
}
export interface PracticeRun {
  activityId: string;
  startedAt: number;
  /** 每輪秒數。 */
  seconds: number;
  /** 最多幾輪（原題再做一次時：答錯最多小題的同學要做幾題）。 */
  rounds: number;
  /** 原題再做一次：每位同學把自己答錯的原題逐題再做一次（不另外出題）；答對答錯都換下一題，全對才算通過。 */
  retry?: boolean;
}
/** 一位同學的補救練習紀錄：開始時間與每一輪的作答。 */
export interface PracticeEntry {
  seat: number;
  start: number;
  subs: { round: number; value: string; correct: boolean; at: number }[];
  /** 原題再做一次：要重做的小題（從 0 起算，依序一輪一題）。 */
  items?: number[];
}
export interface PracticeView {
  run: PracticeRun;
  /** 老師：全部同學；學生：只有自己。 */
  entries: PracticeEntry[];
  /** 每輪題目（只有題目文字）；老師另外從課程看得到答案。 */
  prompts: string[];
  /** 已結束的輪次才公布答案與說明。 */
  reveals: { round: number; answer: string; explanation?: string }[];
}
export interface SessionView {
  session: Omit<Session, 'quiz'> & { quiz?: ViewQuizRun | null };
  lesson: Lesson;
  answers: Answer[];
  aggregate: {
    counts: Record<string, number>;
    submitted: number;
    total: number;
    correct?: number;
    /** 上線人數（全班目標條的分母；老師、或公布結果後的學生才有）。 */
    online?: number;
  };
  whiteboard: Record<string, Stroke[]>;
  grades: Grade[];
  /** 只給老師：每個座號最後出現時間、目前是否上線（有即時連線或 75 秒內有動作）、這一頁是否已作答。 */
  roster?: { seat: number; lastSeen?: string; online?: boolean; answered?: boolean }[];
  /** 伺服器時間（毫秒），用來校正各裝置的倒數計時。 */
  serverNow?: number;
  /** 補救練習；學生端只有在自己被派到練習時才有。 */
  practice?: PracticeView;
  /** 只給老師：最近的彈幕。 */
  danmaku?: Danmaku[];
  /** 形成性評量／PK（有進行中或剛結束的才有）。 */
  quiz?: QuizView;
  /** 老師：錯題紀錄與 PK 戰績（這一課有題庫、做過測驗才有）。 */
  quizRecord?: QuizRecord;
  /** 老師：可以派的間隔複習（上一課錯最多的題型）。 */
  spaced?: { title: string; topics: string[] };
  /** 魔王戰（進行中或剛結束）。 */
  raid?: RaidView;
  /** 老師：這一節魔王戰的冒險地圖（全班打倒過哪幾隻魔王、最快幾毫秒）。 */
  raidMap?: { title: string; section?: string; wins: Partial<Record<RaidDifficulty, { at: number; ms: number }>> };
  /** 步驟格鬥（進行中或剛結束）。 */
  duel?: DuelView;
  /** 十字交乘對戰（進行中或剛結束）。 */
  cross?: CrossLiveView;
  /**
   * 學生：作答開放中時彈幕有限制（只有答對的同學能送，這一題每人 3 則）。
   * limited 為 false 表示平常時間，不限則數。
   */
  danmakuQuota?: { limited: boolean; eligible: boolean; left: number };
}
export interface LessonSummary {
  id: string;
  title: string;
  description: string;
  subject: string;
  duration: number;
  slideCount: number;
  vizCount: number;
  activityCount: number;
  phases: string[];
}
export interface RaidGameSummary {
  lessonId: string;
  lessonTitle: string;
  title: string;
  section: string;
}
export interface Dashboard {
  lessons: Lesson[];
  classes: Classroom[];
  sessions: Session[];
  /** 來自專案 content/lessons 的課程 ID。 */
  catalog?: string[];
}
export interface DashboardLite {
  lessons: LessonSummary[];
  classes: Classroom[];
  sessions: Session[];
  catalog?: string[];
  raids?: RaidGameSummary[];
}
export type AppMode = 'demo' | 'cloudflare' | 'supabase';
export interface AppConfig {
  mode: AppMode;
  aiConfigured: boolean;
  version: string;
  /** 教師帳號提示（只在 demo 模式提供預設值，正式模式不回傳）。 */
  teacherHint?: string;
}
/** 免費額度用量（設定頁）。Cloudflare 免費方案：儲存 5 GB、每天寫入 10 萬列。 */
export interface StorageUsageInfo {
  /** 這個部署模式有沒有用量資料（Supabase 模式沒有）。 */
  available: boolean;
  /** 課堂資料（課程、班級、作答、白板、批改）大小，位元組。 */
  dataBytes: number;
  /** 作答照片／手寫圖：張數與大約大小（位元組）。 */
  photos: number;
  photoBytes: number;
  /** 回家作業照片（存在 Durable Object 時算在 photoBytes 裡）。 */
  homeworkPhotoBytes?: number;
  /** 新照片存在哪裡：R2、Supabase 或 Durable Object。 */
  photoStorage?: 'r2' | 'supabase' | 'durable';
  /** 存在 R2 的照片（原始大小，位元組；不算在 Durable Object 的 5 GB）。 */
  r2Bytes?: number;
  /** 今天（UTC）大約寫入的列數。 */
  rowsToday: number;
  sessions: number;
  archived: number;
  limits: { storageBytes: number; rowsPerDay: number };
}
export interface AiSettings {
  /** 最近一次 AI 呼叫失敗的原因（沒有就省略）。 */
  lastError?: { at: number; path: string; message: string };
  configured: boolean;
  source: 'teacher' | 'env' | 'none';
  provider: string;
  baseUrl: string;
  model: string;
  keyHint: string;
  dailyLimit: number;
  usedToday: number;
}

/** 一場步驟格鬥。 */
export interface DuelRun {
  id: string;
  startedAt: number;
  seconds: number;
  endedAt?: number;
  /** 座號 → 隊伍（開戰時依程度平均分隊；之後才加入的分到人少的一隊）。 */
  teams: Record<string, DuelTeam>;
}
/** 一位同學在這一場的狀態（只在伺服器）。 */
export interface DuelSeat {
  /** 目前這一題：題目、第幾步、選規則或填算式、這一小步錯幾次、規則選項與數字卡的順序。 */
  cur?: { id: string; step: number; phase: 'rule' | 'fill'; wrong: number; rules: string[]; tiles: string[] };
  /** 這一題已經完成的每一步填了什麼。 */
  vals: string[][];
  /** 做過的題目、完成幾題。 */
  done: string[];
}
export interface DuelResult {
  seat: number;
  team: DuelTeam;
  damage: number;
  finished: number;
  steps: number;
  wrong: number;
  hints: number;
  /** 第一次就對的比例（0–100）。 */
  acc: number;
  badges: string[];
}
export interface DuelView {
  run: DuelRun;
  title: string;
  size: Record<DuelTeam, number>;
  state: DuelState;
  /** 學生：自己的隊伍、目前的題目。 */
  mine?: {
    team?: DuelTeam;
    problem?: {
      id: string;
      family: string;
      start: DuelTok[];
      /** 共幾步、現在第幾步（從 0 起算）、選規則或填算式。 */
      total: number;
      step: number;
      phase: 'rule' | 'fill';
      /** 已經完成的步驟（規則與填好的算式）。 */
      done: { rule: string; line: DuelTok[] }[];
      /** 選規則：選項（規則 ID）。填算式：這一步的規則、算式（含空格）與數字卡。 */
      rules?: string[];
      rule?: string;
      line?: DuelTok[];
      tiles?: string[];
      wrong: number;
      /** 連錯兩次的提示：正確的規則，或第一格要填的數字。 */
      hint?: string;
    };
  };
  results?: DuelResult[];
  /** 老師：各規則全班的正確率（低的在前，最需要加強）。 */
  weak?: { rule: string; ok: number; n: number }[];
}

/** 一場十字交乘對戰（設定、分隊；學生也看得到，不含題目）。 */
export interface CrossRun {
  id: string;
  startedAt: number;
  /**
   * 老師選的重點（shared/game-focus.ts）。8ccf588 存的舊場次沒有這個欄位：照 level 對應（crossRunFocus）。
   */
  focus?: CrossFocusId;
  /** 起始等級（重點的等級；混合是 1，實際每題由伺服器決定）；lock＝不自動進到下一個重點（混合一律 true）。 */
  level: CrossLevel;
  lock: boolean;
  /** 限時秒數（0＝不限時）與到期時間（暫停的時間會往後延）。 */
  seconds: number;
  deadline: number | null;
  pausedAt: number | null;
  endedAt?: number;
  /** 紅藍拔河：開著才分隊；兩隊平均分差到 margin 就獲勝。 */
  team: boolean;
  margin: number;
  teams: Record<string, DuelTeam>;
  winner: DuelTeam | 'draw' | null;
}
/** 學生的一題：原式、卡片（正解＋干擾卡，順序打亂）、左欄是否固定、L3 公因數選項。不含答案。 */
export interface CrossLiveItem {
  id: string;
  level: CrossLevel;
  poly: Trinomial;
  leadLocked: boolean;
  cards: CrossCard[];
  kOptions?: number[];
}
/** 學生自己的統計（伺服器算好的，前端直接指派）；cool＝答錯後冷卻到什麼時候（伺服器時間）。 */
export interface CrossLiveMine {
  score: number;
  streak: number;
  correct: number;
  attempts: number;
  level: CrossLevel;
  cool?: number;
}
/** 送出後伺服器的判定（送出後才有因式分解）。 */
export interface CrossLiveResult {
  /** 這是哪一題的判定。 */
  itemId: string;
  ok: boolean;
  /** k：公因數選錯；sign2：「提出負號」選錯；其他是十字圖的原因。 */
  reason: CrossJudge['reason'] | 'k' | 'sign2';
  products: [number | null, number | null];
  sum: number | null;
  target: number;
  k: number;
  /** 因式分解（LaTeX）與原式（LaTeX）。 */
  factored: string;
  poly: string;
  points: { base: number; speed: number; streak: number; total: number };
  score: number;
  streak: number;
  level: CrossLevel;
  levelUp: boolean;
  ms: number;
  mine: CrossLiveMine;
}
export interface CrossLiveRow {
  seat: number;
  score: number;
  correct: number;
  attempts: number;
  streak: number;
  best: number;
  level: CrossLevel;
  team?: DuelTeam;
}
export interface CrossLiveView {
  run: CrossRun;
  /** 剩下幾毫秒（不限時是 null）。 */
  left: number | null;
  teams?: { size: Record<DuelTeam, number>; total: Record<DuelTeam, number>; avg: Record<DuelTeam, number> };
  /** 老師：排行、全班答對／作答數、最近送出的題目（只有原式）。 */
  rows?: CrossLiveRow[];
  totals?: { players: number; correct: number; attempts: number };
  /** id＝題目 ID（「公布」用，不會變）；n＝這位同學的第幾題。 */
  recent?: { seat: number; id: string; n: number; ok: boolean; points: number; at: number; level: CrossLevel; poly: string }[];
  /** 學生：自己的分數、連對、等級、冷卻、名次與目前這一題。 */
  mine?: CrossLiveMine & { team?: DuelTeam; rank?: number; players: number; item?: CrossLiveItem };
}

/* ───────────── 學習紀錄與回家作業 ───────────── */
/** 108 課綱代碼（學習表現 n-IV-x、學習內容 N-8-x），敘述抄自備課用書。 */
export interface CurriculumCode {
  code: string;
  text: string;
}
/** 回家作業手寫題（content/homework）：答案只在伺服器與老師端。 */
export interface HomeworkVariant {
  stem: string;
  figure?: string;
  answer: string;
  solution: string;
  /** 作答空間：1 短、2 中、3 長。 */
  space?: 1 | 2 | 3;
}
/** 一個題型：id、topic 和課後檢核題庫的題位一樣。 */
export interface HomeworkSlot {
  id: string;
  topic: string;
  /** 對應這課 objectives 的第幾條。 */
  objective: number;
  performance: string[];
  content: string[];
  variants: HomeworkVariant[];
}
export interface HomeworkBank {
  lessonId: string;
  /** 同一節的各課相同（例如 "8-2-2"），整節作業用。 */
  section: string;
  title: string;
  source?: string;
  curriculum: { performance: CurriculumCode[]; content: CurriculumCode[] };
  slots: HomeworkSlot[];
  /** 課堂上的作答屬於哪個題型：IRS 頁、魔王戰題目 topic（「課程 id:題位 id」）、步驟格鬥題目 family。 */
  links?: {
    /** 頁面 ID → 題位（整頁一筆作答時用）。 */
    activities?: Record<string, string[]>;
    /** 多小題的頁：頁面 ID → 每一小題各自的題位（依 activity.items 順序）。有列就逐小題對，不用整頁的對應。 */
    items?: Record<string, string[][]>;
    raidTopics?: Record<string, string>;
    /** 魔王戰裡刻意不對到題型的 topic（例如前一節的先備題），只算總答對率。 */
    raidSkip?: string[];
    /** family → 題位 id 或「課程 id:題位 id」（累積的步驟格鬥也列前面課的 family）。 */
    duelFamilies?: Record<string, string>;
  };
}
export type RecordSource = 'irs' | 'quiz' | 'pk' | 'review' | 'spaced' | 'practice' | 'raid' | 'duel' | 'homework';
/** 一筆作答紀錄。slot 是「課程 id:題位 id」（對得到題型時才有）。 */
export interface LearningRecord {
  at: number;
  seat: number;
  lessonId: string;
  source: RecordSource;
  /** 頁面 ID、題位 ID、魔王戰題目 ID… */
  item: string;
  slot?: string;
  correct: boolean | null;
  /** 同一次作答對到兩個以上題型時，第二筆起標 true：各題型都算，但總答對率只算一次。 */
  dup?: boolean;
  sessionId?: string;
  homeworkId?: string;
}
/** 題型的說明（學習紀錄、作業畫面用）。 */
export interface SlotInfo {
  lessonId: string;
  lessonTitle: string;
  topic: string;
  objective: string;
  performance: string[];
  content: string[];
}
export interface LearningRecords {
  classId: string;
  className: string;
  seats: number;
  records: LearningRecord[];
  slots: Record<string, SlotInfo>;
  codes: Record<string, string>;
}
/** 派發前的建議：每個座號的答對率、作答數，以及最弱的題型。 */
export interface HomeworkPlan {
  lessonIds: string[];
  title: string;
  scope: 'lesson' | 'section';
  seats: { seat: number; acc: number | null; n: number; weak: { slot: string; topic: string; acc: number | null }[] }[];
  /** 預設勾選：答對率最低的 1/3（有作答紀錄的同學）。 */
  suggested: number[];
  /** 這一課可以派整節作業：整節包含哪些課。 */
  section?: { id: string; lessonIds: string[]; title: string };
}
export interface HomeworkItem {
  lessonId: string;
  slot: string;
  variant: number;
}
/** 外框 [左, 上, 右, 下]，相對整張照片（0–1，左上角 0,0）。 */
export type HomeworkStepBox = [number, number, number, number];
/** 答錯的題目裡，第一個做錯的步驟。沒有 photo、box（座標不可信、照片已清除、老師自己加的）時只顯示文字，不圈。 */
export interface HomeworkStep {
  /** 學生寫錯的內容。 */
  wrong: string;
  /** 為什麼錯。 */
  why: string;
  /** 應該怎麼改。 */
  fix: string;
  photo?: number;
  box?: HomeworkStepBox;
  /** 老師改寫過說明。 */
  teacher?: boolean;
}
/** 一題的批改：correct＝null 表示看不清楚或沒寫；x、y 是答案在第 photo 張照片上的位置（0–1）。舊紀錄沒有 step。 */
export interface HomeworkMark {
  correct: boolean | null;
  read: string;
  comment: string;
  photo?: number;
  x?: number;
  y?: number;
  /** 做錯的步驟；只有 correct＝false 時顯示（老師改判成對時保留，改回錯又會出現）。 */
  step?: HomeworkStep;
  /** 老師改判過。 */
  teacher?: boolean;
}
export interface HomeworkResult {
  items: HomeworkMark[];
  feedback: string;
  score: number;
  max: number;
  mode: 'live' | 'mock';
  gradedAt: string;
}
export type HomeworkStatus = 'assigned' | 'queued' | 'grading' | 'graded' | 'error';
export interface HomeworkPhoto {
  id: string;
  type: string;
  bytes: number;
  at: string;
  /** 存在 R2（沒有＝Durable Object 或 Supabase，改用 R2 之前的照片）。 */
  where?: 'r2';
  /** 內容指紋：同一張照片重傳（例如回應沒收到）不會變成兩張。 */
  hash?: string;
}
export interface HomeworkSheet {
  seat: number;
  /** QR code 裡的上傳憑證（學生不用登入就能上傳自己這一份）。 */
  token: string;
  items: HomeworkItem[];
  status: HomeworkStatus;
  photos: HomeworkPhoto[];
  submittedAt?: string;
  submissions?: number;
  /** 這一次批改排進佇列的時間（批改中又重新送出時，舊的結果不寫回）。 */
  jobAt?: string;
  /** 批改租約：正在批改的那一次（id）與期限。寫回結果前佇列不移除；逾期沒寫回（程序中斷、寫入失敗）就重新批改。 */
  lease?: { id: string; until: number };
  /** 派發時已把題目、附圖、答案、詳解凍結存檔（vault 的 hwq:<作業>/<座號>）；之後改題庫不影響這份作業。 */
  frozen?: boolean;
  /** 最近 12 次上傳的「請求 ID|照片雜湊」：同一個請求重送（回應沒收到、延遲重送）不會再做一次；同一個 ID 換了照片回 409。 */
  uploads?: string[];
  /** 成績版本：每次批改寫入、老師改判、訂正清掉成績都加 1。學生訂正要帶這個版本（restartOf）。 */
  version?: number;
  result?: HomeworkResult;
  error?: string;
}
export interface Homework {
  id: string;
  ownerId: string;
  classId: string;
  className: string;
  title: string;
  lessonIds: string[];
  scope: 'lesson' | 'section';
  createdAt: string;
  sheets: Record<string, HomeworkSheet>;
}
/** 作業清單用的摘要（存在主檔）。 */
export interface HomeworkMeta {
  id: string;
  ownerId: string;
  classId: string;
  className: string;
  title: string;
  lessonIds: string[];
  scope: 'lesson' | 'section';
  createdAt: string;
  sheets: Record<string, { status: HomeworkStatus; score?: number; max?: number; photoBytes?: number; photoCount?: number; r2Bytes?: number }>;
}
/** 作業卷上的一題（印 PDF、學生看結果用）；answer、solution 只給老師，或批改後給學生。 */
export interface HomeworkQuestion {
  n: number;
  slot: string;
  topic: string;
  stem: string;
  figure?: string;
  space: 1 | 2 | 3;
  answer?: string;
  solution?: string;
}
/** 一位同學的作業卷（老師下載 PDF、學生打開 QR code 連結時看到的）。 */
export interface HomeworkSheetView {
  homeworkId: string;
  title: string;
  className: string;
  seat: number;
  createdAt: string;
  /** QR code 連結（含憑證）。 */
  url: string;
  status: HomeworkStatus;
  questions: HomeworkQuestion[];
  photos: HomeworkPhoto[];
  submittedAt?: string;
  result?: HomeworkResult;
  error?: string;
  /** 成績版本（訂正時帶回 restartOf）。 */
  version?: number;
  /** 送出過幾次（一般上傳時帶回 round）。 */
  round?: number;
}

/* ───────────── 數感練功坊（題庫練習；資料存 D1，見 docs/PRACTICE.md） ───────────── */
export type BankSource = '會考' | '翰林' | '科資' | '自編';
export type BankQType = 'choice' | 'essay';
/** 題庫一題（老師端）。學生端在交卷前只拿得到 WorkshopPaperItem。 */
export interface BankQuestion {
  id: string;
  source: BankSource;
  sourceSet: string;
  sourceNote: string;
  year: number | null;
  num: number;
  book: string;
  chapter: string;
  section: string;
  topic: string;
  perf: string[];
  codes: string[];
  difficulty: string;
  passRate?: number | null;
  empiricalDifficulty?: string;
  qtype: BankQType;
  stem: string;
  options: string[];
  answer: string;
  answerRich: string;
  solution: string;
  steps: string[];
  trap: string;
  /** 題目圖網址（/api/practice/images/…，登入後才讀得到）。 */
  image: string;
  solutionImage?: string;
}
export interface BankFilter {
  book?: string;
  chapter?: string;
  /** 學習表現或學習內容代碼。 */
  code?: string;
  source?: string;
  sourceSet?: string;
  year?: number;
  difficulty?: string;
  passBand?: 'high' | 'mid' | 'low';
  qtype?: BankQType;
  q?: string;
}
export interface BankFacets {
  total: number;
  books: { book: string; chapters: string[] }[];
  sources: { source: string; sets: string[] }[];
  years: number[];
  codes: { code: string; text: string }[];
  difficulties: string[];
}
export interface WorkshopExamItem {
  position: number;
  questionId: string;
  points: number;
}
export interface WorkshopExam {
  id: string;
  title: string;
  note: string;
  createdAt: number;
  updatedAt: number;
  items: WorkshopExamItem[];
  /** 已經派出去的次數（派過就不能改題目）。 */
  assigned: number;
}
export type WorkshopReveal = 'submit' | 'due';
export interface WorkshopAssignment {
  id: string;
  examId: string;
  classId: string;
  className: string;
  title: string;
  opensAt: number;
  dueAt: number;
  reveal: WorkshopReveal;
  createdAt: number;
  questionCount: number;
  /** 老師端：已交卷人數、作答中人數、全班座號數。 */
  submitted?: number;
  started?: number;
  seats?: number;
  /** 班級已經刪掉（老師端顯示，只能刪除）。 */
  classMissing?: boolean;
}
/** 學生端作答畫面的一題：沒有答案、詳解。 */
export interface WorkshopPaperItem {
  position: number;
  questionId: string;
  qtype: BankQType;
  options: string[];
  points: number;
  image: string;
}
export type WorkshopStatus = 'upcoming' | 'open' | 'started' | 'submitted' | 'closed';
/** 學生端清單的一份卷。 */
export interface WorkshopStudentItem {
  id: string;
  title: string;
  opensAt: number;
  dueAt: number;
  questionCount: number;
  status: WorkshopStatus;
  score?: number;
  maxScore?: number;
  correct?: number;
  total?: number;
}
export interface WorkshopResultItem {
  position: number;
  questionId: string;
  answer: string;
  isCorrect: boolean | null;
  points: number;
  earned: number | null;
  status: 'auto' | 'pending' | 'reviewed';
  /** 公布後才有。 */
  correctAnswer?: string;
  solution?: string;
  steps?: string[];
  trap?: string;
  solutionImage?: string;
  topic?: string;
  /** 交卷之後題庫修正過這一題（詳解是修正後的版本）。 */
  revised?: boolean;
}
/** 學生打開一份卷：作答中（paper＋answers）或交卷後（result）。 */
export interface WorkshopStudentView {
  assignment: WorkshopStudentItem & { reveal: WorkshopReveal };
  serverNow: number;
  paper: WorkshopPaperItem[];
  /** 作答中暫存的答案：題號 → 選項。 */
  answers: Record<string, string>;
  /** 這份作答的 ID：暫存、交卷時帶回（換人、舊畫面的請求不會寫進別份作答）。 */
  attemptId?: string;
  startedAt?: number;
  submittedAt?: number;
  autoSubmitted?: boolean;
  /** 交卷後才有；詳解依 reveal 規則（交卷後或截止後）。 */
  result?: {
    score: number;
    maxScore: number;
    correct: number;
    total: number;
    revealed: boolean;
    items: WorkshopResultItem[];
  };
}
/** 老師成績頁。 */
export interface WorkshopGrades {
  assignment: WorkshopAssignment;
  items: (WorkshopExamItem & { answer: string; topic: string; correctRate: number | null; answered: number; picks: Record<string, number> })[];
  students: {
    seat: number;
    status: 'none' | 'started' | 'submitted';
    startedAt?: number;
    submittedAt?: number;
    autoSubmitted?: boolean;
    score?: number;
    maxScore?: number;
    correct?: number;
    /** 題號 → 學生答案；交卷後才有。 */
    answers?: Record<string, string>;
    marks?: Record<string, boolean | null>;
  }[];
  average: number | null;
}
