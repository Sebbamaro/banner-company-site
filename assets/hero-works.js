const heroTrack = document.querySelector('#hero-work-track');
const heroControls = document.querySelector('.hero-work-controls');
const heroPosition = heroControls.querySelector('.hero-work-position');
const heroCount = heroTrack.children.length;

function currentSlide() {
  return Math.round(heroTrack.scrollLeft / heroTrack.clientWidth);
}

function moveHeroSlide(direction) {
  const index = (currentSlide() + direction + heroCount) % heroCount;
  heroTrack.scrollTo({
    left: index * heroTrack.clientWidth,
    behavior: 'instant',
  });
}

heroControls.querySelector('.hero-work-prev').addEventListener('click', () => moveHeroSlide(-1));
heroControls.querySelector('.hero-work-next').addEventListener('click', () => moveHeroSlide(1));
heroTrack.addEventListener('scroll', () => {
  const label = `${currentSlide() + 1} / ${heroCount}`;
  if (heroPosition.textContent !== label) heroPosition.textContent = label;
}, { passive: true });
heroControls.hidden = false;
