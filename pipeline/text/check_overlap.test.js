// check_overlap.js 的回归测试（CI：.github/workflows/check.yml）。
// 发布的译文 HTML 在 Chromium 和 WebKit 里、原字距和加宽 0.02em 时都必须 0 处重叠；
// 反向验证：同样的检查在 v1.1.0 上要找出已知的 3 处（第 1 页抄送栏两处、第 2 页标题一处），证明它查得出问题。
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs'), os = require('os'), path = require('path');
const { execFileSync } = require('child_process');
const { findOverlaps, missingChars } = require('./check_overlap.js');

const ROOT = path.join(__dirname, '../..');
const LATEST = path.join(ROOT, 'translation/Anthropic S-1 中文译文.html');
const BROWSERS = ['chromium', 'webkit'];

test('固定字体子集包含发布译文用到的全部汉字', () => {
  assert.deepEqual(missingChars(fs.readFileSync(LATEST, 'utf8')), [], '按 check-fonts/README.md 重新生成字体子集');
});

for (const browser of BROWSERS) {
  test(`${browser}：发布的译文文字不互相压住，字体略宽（+0.02em）时也不会`, async () => {
    const r = await findOverlaps(LATEST, { browser, spacings: ['0', '0.02em'] });
    assert.deepEqual(r['0'], []);
    assert.deepEqual(r['0.02em'], []);
  });

  test(`${browser}：反向验证，v1.1.0 加宽后查出封面抄送栏和第 2 页标题的 3 处重叠`, async () => {
    // v1.1.0 的译文 HTML 从 git 历史里取（提交 ea84712 = v1.1.0 发布），CI 检出时要带完整历史
    const file = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 's1-')), 'v1.1.0.html');
    fs.writeFileSync(file, execFileSync('git', ['show', 'ea84712:translation/Anthropic S-1 中文译文.html'], { cwd: ROOT, maxBuffer: 1 << 26 }));
    const r = await findOverlaps(file, { browser, spacings: ['0', '0.02em'], maxPages: 3 });
    assert.deepEqual(r['0'], [], 'v1.1.0 在测量用的字宽下本来不重叠（问题只在字体略宽时出现）');
    const hits = r['0.02em'].join('\n');
    assert.equal(r['0.02em'].length, 3, hits);
    assert.match(hits, /第 1 页.*Scott Booth Anthropic, PBC/);
    assert.match(hits, /第 1 页.*Calise Y\. Cheng/);
    assert.match(hits, /第 2 页「Anthropic, PBC」/);
  });
}
