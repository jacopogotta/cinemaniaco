(() => {
  const KEY = (window.CIAK_CONFIG || {}).tmdbKey || "";
  const LS = "ciak:poster:v1";
  const mem = new Map();
  const queue = [];
  let active = 0;
  let cache = {};
  try { cache = JSON.parse(localStorage.getItem(LS) || "{}"); } catch (e) { cache = {}; }
  let timer = null;
  const save = () => {
    clearTimeout(timer);
    timer = setTimeout(() => { try { localStorage.setItem(LS, JSON.stringify(cache)); } catch (e) {} }, 400);
  };
  const run = () => {
    while (active < 6 && queue.length) {
      const [id, done] = queue.shift();
      active++;
      fetch(`https://api.themoviedb.org/3/find/${id}?api_key=${encodeURIComponent(KEY)}&external_source=imdb_id&language=it-IT`)
        .then(r => (r.ok ? r.json() : null))
        .then(j => {
          const m = j && j.movie_results && j.movie_results[0];
          const p = (m && m.poster_path) || "";
          if (j) { cache[id] = p; save(); }
          done(p);
        })
        .catch(() => done(""))
        .finally(() => { active--; run(); });
    }
  };
  const path = id => {
    if (!mem.has(id)) {
      mem.set(id, id in cache ? Promise.resolve(cache[id]) : new Promise(res => { queue.push([id, res]); run(); }));
    }
    return mem.get(id);
  };
  window.ciakPosters = KEY !== "";
  window.ciakPoster = (id, size = "w500") => {
    if (!KEY || !id) return Promise.resolve(null);
    return path(id).then(p => (p ? `https://image.tmdb.org/t/p/${size}${p}` : null));
  };
  window.ciakLoadImage = url => new Promise(res => {
    if (!url) return res(null);
    const im = new Image();
    im.onload = () => res(url);
    im.onerror = () => res(null);
    im.src = url;
  });
})();
