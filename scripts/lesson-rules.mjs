// 共用教材建置／測試規則：避免建置腳本與測試各自複製判斷造成規則漂移。
const norm = (v) => String(v || '').replace(/\s+/g, '');

/**
 * 數學科停用「出場券／用自己的話說（short）」打字題（老師 2026-12-03 規定）；
 * 規則同時正規化空白並檢查 phase、eyebrow、title 與 activity.prompt；
 * 普通課中數學 short 思考題與非數學科目出場券一律放行。
 */
export function isForbiddenMathShortExit(lesson, slide) {
  if (!/數學/.test(String(lesson?.subject || ''))) return false;
  if (slide?.activity?.type !== 'short') return false;
  const phase = norm(slide.phase);
  const eyebrow = norm(slide.eyebrow);
  const title = norm(slide.title);
  const prompt = norm(slide.activity?.prompt);
  return (
    phase.includes('出場券') ||
    phase.includes('用自己的話') ||
    eyebrow.includes('出場券') ||
    eyebrow.includes('用自己的話') ||
    title.includes('出場券') ||
    title.includes('用自己的話') ||
    prompt.includes('出場券') ||
    prompt.includes('用自己的話')
  );
}
