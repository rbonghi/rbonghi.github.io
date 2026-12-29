document.addEventListener('click', event => {
  const link = event.target.closest('a.youtube-preview');
  if (!link || event.defaultPrevented || event.button !== 0 ||
      event.ctrlKey || event.shiftKey || event.altKey || event.metaKey) return;

  const id = link.dataset.youtube;
  if (!/^[\w-]{11}$/.test(id)) return;
  event.preventDefault();
  const player = document.createElement('iframe');
  player.title = link.getAttribute('aria-label');
  player.allow = 'autoplay; encrypted-media; picture-in-picture';
  player.allowFullscreen = true;
  player.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1';
  link.replaceWith(player);
  player.focus();
});
