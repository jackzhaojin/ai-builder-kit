"""Load film.json, the one file that holds everything about a film that is not code.

Every script in this folder imports this module and nothing project-specific lives in the scripts. The film folder
is the current directory, or the directory given with --film DIR. See references/film-json.md for every key.
"""
import html.parser
import json
import pathlib
import re
import sys


def film_dir(argv=None):
    """The film folder: --film DIR if given, else the current directory. It must hold film.json."""
    argv = sys.argv[1:] if argv is None else argv
    if "-h" in argv or "--help" in argv:       # the scripts that parse their own options answer this themselves
        import __main__
        print((__main__.__doc__ or "").strip())
        sys.exit(0)
    d = pathlib.Path(argv[argv.index("--film") + 1]) if "--film" in argv else pathlib.Path.cwd()
    d = d.resolve()
    if not (d / "film.json").exists():
        sys.exit(f"No film.json in {d}. Run from the film folder or pass --film DIR.")
    return d


def load(here=None):
    here = here or film_dir()
    film = json.loads((here / "film.json").read_text())
    film.setdefault("fps", 30)
    film.setdefault("width", 1920)
    film.setdefault("height", 1080)
    film.setdefault("captions", {})
    for k, v in (("max_chars", 48), ("min_show", 1.5), ("hold", 0.45), ("burn", True)):
        film["captions"].setdefault(k, v)
    film.setdefault("mix", {})
    for k, v in (("lufs", -13.8), ("ceil", 0.79)):
        film["mix"].setdefault(k, v)
    film.setdefault("music", {})
    # a film that names music.level and not music.under was mixed before 3.3.11 (see older_mix)
    film["music"]["older"] = "level" in film["music"] and "under" not in film["music"]
    for k, v in (("file", "audio/music_raw.mp3"), ("lead", 0.0), ("under", 9.0), ("level", 0.12), ("duck", 0.0), ("crossfade", 0.04), ("beat", 0.5), ("phrase", 8)):
        film["music"].setdefault(k, v)
    film.setdefault("look", {})
    for k, v in (("comment", ""), ("ground", "#121212"), ("ink", "#ffffff"), ("font", '"Inter", sans-serif'), ("accent", "#ff4b36")):
        film["look"].setdefault(k, v)
    film.setdefault("note", "")
    film.setdefault("voice", {})
    for k, v in (("model", "eleven_multilingual_v2"), ("output_format", "mp3_44100_128"), ("settings", {})):
        film["voice"].setdefault(k, v)
    if "main" not in film:
        film["main"] = next(iter(film["cuts"]))
    if film["main"] not in film["cuts"]:
        sys.exit(f'film.json: "main" is "{film["main"]}", which is not one of its cuts ({", ".join(film["cuts"])}). '
                 'When a cut is renamed, "main" has to follow.')
    film.setdefault("work", ".film")
    return film


def work_dir(here, film=None):
    """Where the scripts keep what is not the film: stems, logs, sheets, test and deep-test reports. ".film" in the
    film folder unless film.json names another folder with "work". Keep it out of git."""
    film = film or load(here)
    return here / film["work"]


def args(argv=None):
    """The command line without --film DIR: what is left is the script's own arguments."""
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--film" in argv:
        i = argv.index("--film")
        del argv[i:i + 2]
    return argv


def option(argv, name, default=None):
    """The value after an option such as -o or --sample, and the arguments without the pair."""
    argv = list(argv)
    if name not in argv:
        return default, argv
    i = argv.index(name)
    if i + 1 >= len(argv):
        sys.exit(f"{name} needs a value.")
    value = argv[i + 1]
    del argv[i:i + 2]
    return value, argv


def cut_of(film, argv=None):
    """The cut named on the command line (a key of film["cuts"]), else the main cut."""
    argv = sys.argv[1:] if argv is None else argv
    return next((a for a in argv if a in film["cuts"]), film["main"])


def older_mix(film, cut):
    """Whether a cut is mixed the way every cut was before 3.3.11, byte for byte: film.json names music.level and not
    music.under. A cut's own "under" gives that cut the mix of today and leaves the others in the file as they were."""
    return film["music"]["older"] and "under" not in film["cuts"][cut]


def suffix(film, cut):
    """Every file written for a cut but the main one carries this suffix: mix-180.wav, words-180.json, ..."""
    return "" if cut == film["main"] else f"-{cut}"


class _Type(html.parser.HTMLParser):
    def __init__(self): super().__init__(); self.skip = 0; self.out = []
    def handle_starttag(self, tag, attrs): self.skip += tag in ("style", "script")
    def handle_endtag(self, tag): self.skip -= tag in ("style", "script")
    def handle_data(self, d):
        if not self.skip and d.strip(): self.out.append(" ".join(d.split()))


def type_on(page):
    """The pieces of type in a scene's page (its HTML text), in order. Type that its script writes, or that is part of a
    recording or a picture, is not in the page and not seen here."""
    t = _Type(); t.feed(re.sub(r"<!--.*?-->", "", page, flags=re.S))
    return t.out


MAX_WORDS = 12      # words of its own type a scene shows, when film.json does not say


def words_on(page):
    """How many words a scene's page puts on screen, a number counted as one."""
    return sum(bool(re.search(r"\w", w)) for piece in type_on(page) for w in piece.split())


def word_limit(film, cut, sid):
    """The most words a scene may show: "max_words", or the scene's own number in the cut's "wordy" ([[scene, words, why], ...])."""
    return next((int(n) for s, n, _ in film["cuts"][cut].get("wordy", []) if s == sid), int(film.get("max_words", MAX_WORDS)))


def scenes(film, cut):
    """The scenes of a cut, in order, as (composition id, start, duration)."""
    return [tuple(s) for s in film["cuts"][cut]["scenes"]]


def render_path(here, film, cut):
    """Where the finished file of a cut goes: renders/<name>.mp4 for the main cut, renders/<name>-<cut>s.mp4 else."""
    return here / "renders" / (f"{film['name']}.mp4" if cut == film["main"] else f"{film['name']}-{cut}s.mp4")


def cut_for_file(film, mp4_duration):
    """The cut a finished file belongs to, found by its length."""
    best = min(film["cuts"], key=lambda c: abs(float(film["cuts"][c]["total"]) - mp4_duration))
    if abs(float(film["cuts"][best]["total"]) - mp4_duration) > 1.0:
        sys.exit(f"No cut in film.json is {mp4_duration:.1f} s long (nearest: {best}).")
    return best
