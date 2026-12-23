# The Testoor site

The site of [Testoor](https://github.com/mayouni/testoor), Softanza's testing framework. Every page is written by `tools/build.py`,
which reads each test, command and result from the book's chapters and from Testoor's own pages.

```
python tools/build.py --book ../testoor-book --testoor ../testoor
python tools/check.py
```

The check reads every link and word, and lays each page out at three widths. The painting of Testour is the book's cover
picture. The fonts carry their licences in `assets/fonts/`.

Testoor is a [Softanza](https://mayouni.github.io/stzsite/) project. © 2020–2026 Mansour Ayouni. MIT licence.
