const films = [...document.querySelectorAll('.film video')];
for (const film of films) film.addEventListener('play', () => {
  for (const other of films) if (other !== film) { other.pause(); other.closest('.film').classList.remove('now'); }
  const card = film.closest('.film');
  if (card.classList.contains('now')) return;
  card.classList.add('now');
  if (!document.fullscreenElement) card.scrollIntoView({ block: 'nearest' });
});
