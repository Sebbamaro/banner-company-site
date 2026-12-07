const reviewTrack = document.querySelector('#review-track');
const controls = document.querySelector('.review-controls');
const previousReview = controls.querySelector('.review-prev');
const nextReview = controls.querySelector('.review-next');

function updateReviewControls() {
  const maxScroll = reviewTrack.scrollWidth - reviewTrack.clientWidth;
  controls.hidden = maxScroll < 2;
  previousReview.setAttribute('aria-disabled', reviewTrack.scrollLeft < 2);
  nextReview.setAttribute('aria-disabled', maxScroll - reviewTrack.scrollLeft < 2);
}

function moveReview(direction) {
  const [first, second] = reviewTrack.children;
  const step = second.offsetLeft - first.offsetLeft;
  const behavior = matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth';
  reviewTrack.scrollBy({ left: direction * step, behavior });
}

previousReview.addEventListener('click', () => moveReview(-1));
nextReview.addEventListener('click', () => moveReview(1));
reviewTrack.addEventListener('scroll', updateReviewControls, { passive: true });
new ResizeObserver(updateReviewControls).observe(reviewTrack);
updateReviewControls();
