(() => {
  const dialog = document.querySelector('.viewer');
  const photo = dialog.querySelector('img');
  const title = dialog.querySelector('strong');
  const count = dialog.querySelector('output');
  const items = [...document.querySelectorAll('.work-open')];
  let index = 0;
  function show(next) {
    index = (next + items.length) % items.length;
    const item = items[index];
    photo.alt = item.querySelector('img').alt;
    photo.src = item.href;
    title.textContent = item.dataset.title;
    count.textContent = (index + 1) + ' / ' + items.length;
  }
  items.forEach((item, i) => {
    item.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || !dialog.showModal) return;
      event.preventDefault();
      show(i);
      dialog.showModal();
    });
  });
  dialog.querySelector('.prev').onclick = () => show(index - 1);
  dialog.querySelector('.next').onclick = () => show(index + 1);
  dialog.querySelector('.close').onclick = () => dialog.close();
  dialog.addEventListener('click', e => {
    if (e.target === dialog) dialog.close();
  });
  dialog.addEventListener('keydown', e => {
    if (e.key === 'ArrowLeft') show(index - 1);
    if (e.key === 'ArrowRight') show(index + 1);
  });
  let start;
  photo.addEventListener('touchstart', e => {
    start = e.touches.length === 1 ? e.touches[0] : null;
  }, {passive:true});
  photo.addEventListener('touchend', e => {
    if (!start) return;
    const end = e.changedTouches[0];
    const dx = end.clientX - start.clientX;
    if (Math.abs(dx) > Math.max(50, Math.abs(end.clientY - start.clientY))) show(index + (dx < 0 ? 1 : -1));
    start = null;
  });
})();
