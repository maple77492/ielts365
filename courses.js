const firstLesson = [
  'I am a student. 身份：主语 + be + 表语。',
  'I study English. 习惯：主语 + 实义动词。',
  'I am studying English. 正在进行：be + doing。',
  'He studies English. 第三人称单数。',
  'I want to improve my English. want to + 动词原形。'
].join('\n\n');

function courseFor(day) {
  return s.courses?.[day] ?? {
    title: topics[day - 1] || (day % 7 === 0 ? '复习考核' : ''),
    body: day === 1 ? firstLesson : ''
  };
}

function validCourse(day, course) {
  const n = Number(day);
  return Number.isInteger(n) && n >= 1 && n <= 365 && String(n) === day &&
    typeof course?.title === 'string' && course.title.trim().length > 0 &&
    typeof course.body === 'string' && course.body.trim().length > 0;
}

function courseSection() {
  const course = courseFor(s.day);
  return `<section>
    <label>学习日 <input aria-label="学习日" type="number" inputmode="numeric" min="1" max="365" required
      value="${s.day}" onchange="if(this.reportValidity()){s.day=this.valueAsNumber;render()}"> / 365</label>
    <h2>${esc(course.title || '本日课程')}</h2>
    <p class="lesson-body">${esc(course.body || '本日尚无详课，可添加课程内容。')}</p>
    <button id="editCourse" onclick="openCourseEditor()">${course.body ? '编辑课程' : '添加课程'}</button>
    <button onclick="go('练习')">语法练习</button>
  </section>`;
}

let editingDay, originalCourse;
function openCourseEditor() {
  editingDay = s.day;
  originalCourse = courseFor(editingDay);
  $('editorHeading').textContent = '编辑 Day ' + String(editingDay).padStart(3,'0') + ' 课程';
  $('courseTitle').value = originalCourse.title;
  $('courseBody').value = originalCourse.body;
  $('courseError').textContent = '';
  $('courseEditor').showModal();
}

function saveCourse(event) {
  event.preventDefault();
  const course = {title: $('courseTitle').value.trim(), body: $('courseBody').value.trim()};
  if (!validCourse(String(editingDay), course)) {
    $('courseError').textContent = '请填写课程标题和正文。';
    return;
  }
  try {
    const latest = JSON.parse(localStorage.getItem('ielts365-v1')) || s;
    const saved = latest.courses?.[editingDay];
    if (saved && (saved.title !== originalCourse.title || saved.body !== originalCourse.body) &&
        !confirm('本日课程已在其他窗口更新。用当前编辑内容覆盖吗？')) return;
    const updated = {...latest, courses: {...latest.courses, [editingDay]: course}};
    localStorage.setItem('ielts365-v1', JSON.stringify(updated));
    s = updated;
  } catch {
    $('courseError').textContent = '保存失败。请先复制正文，再检查浏览器存储空间。';
    return;
  }
  $('courseEditor').close();
  render();
  $('editCourse')?.focus();
  $('courseStatus').textContent = 'Day ' + editingDay + ' 课程已保存到本机。';
}

window.addEventListener('storage', event => {
  if (event.key !== 'ielts365-v1' || !event.newValue) return;
  try {
    const latest = JSON.parse(event.newValue);
    if (validState(latest)) s = latest;
  } catch {}
});
