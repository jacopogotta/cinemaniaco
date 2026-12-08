# Cinemaniaco – giochi per cinefili

Due giochi web per cinefili, in italiano.

- **CASTena**: collega due film saltando tra registi, attori, compositori e direttori della fotografia in comune. Sfida del giorno uguale per tutti e partita libera.
- **Più o meno**: due film a confronto per anno, durata, voto IMDb e popolarità. Vince la serie più lunga.

## Struttura

```
index.html            pagina iniziale
catena/               gioco CASTena e il suo archivio (10.000 film)
piuomeno/             gioco Più o meno e il suo archivio (3.000 film)
assets/config.js      chiave API di TMDB per i poster
assets/poster.js      caricamento dei poster da TMDB con cache
```

## Poster

Inserisci la tua chiave API v3 di TMDB in `assets/config.js`. Senza chiave i giochi funzionano con le locandine tipografiche.

## Dati

Archivio costruito dai dataset non commerciali di IMDb (https://datasets.imdbws.com) con lo script `costruisci_archivio.py`.
Information courtesy of IMDb (https://www.imdb.com). Used with permission for non-commercial use.

This product uses the TMDB API but is not endorsed or certified by TMDB.
