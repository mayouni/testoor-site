#!/usr/bin/env python3
"""Builds the Testoor site: every page, from this one file.

    python tools/build.py --book ../testoor-book --testoor ../testoor --campaigns ../testoor-campaigns

Every test, command and result on a page is read from its source when the site is built: the book's chapters, whose
commands were run when the book was made, and Testoor's own pages. Nothing that a program printed is typed here.
"""
import argparse, html, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("--book", default="../testoor-book"); ap.add_argument("--testoor", default="../testoor"); ap.add_argument("--campaigns", default="../testoor-campaigns")
a = ap.parse_args(); BOOK, TT, CAMP = (ROOT / a.book).resolve(), (ROOT / a.testoor).resolve(), (ROOT / a.campaigns).resolve()
VERSION = re.search(r'pub const version = "(.+?)"', (TT / "build.zig").read_text(encoding="utf-8"))[1]
REPO = "https://github.com/mayouni/testoor"; READER = "https://mayouni.github.io/ayouni/books/testoor/en/"; SHORT = "https://mayouni.github.io/ayouni/books/testoor-short/"; SOFTANZA = "https://mayouni.github.io/stzsite/"
DL = f"{REPO}/releases/download/v{VERSION}/testoor-{VERSION}-"
esc = lambda s: html.escape(s, quote=False)

def chapter(n):
    return next((BOOK / "src/en").glob(f"{n:02d}-*.md")).read_text(encoding="utf-8").replace("\r", "")

def run(n, command):
    """The command in chapter n, whole or by its beginning when no other begins so, and what the chapter shows under it."""
    found = [b for b in re.findall(r"(?ms)^```run[^\n]*\n(.*?)^```", chapter(n)) if b.startswith("> " + command)]
    whole = [b for b in found if b.split("\n")[0] == "> " + command]
    if len(whole or found) > 1:
        (whole or found)[:] = [b for b in (whole or found) if b.split("\n")[1].startswith("KEPT")][:1] or sys.exit(f"build: chapter {n} runs `{command}` more than once")
    if whole or found:
        return (whole or found)[0].rstrip("\n")
    sys.exit(f"build: chapter {n} runs no `{command}`")

def saved(n, path):
    m = re.findall(rf"(?ms)^```save {re.escape(path)}\n(.*?)^```", chapter(n))
    return m[-1].rstrip("\n") if m else sys.exit(f"build: chapter {n} saves no {path}")

def readme(path, begins):
    for b in re.findall(r"(?ms)^```\w*\n(.*?)^```", (TT / path).read_text(encoding="utf-8")):
        if b.startswith(begins):
            return b.rstrip("\n")
    sys.exit(f"build: {path} shows no block that begins {begins!r}")

def haro(s):
    s = re.sub(r'("[^"\n]*")', r"<i>\1</i>", esc(s))
    return "<pre>" + re.sub(r"^(load|Scenario|Given|When|Then|ClockTo|refinement|set|because|by)\b", r"<b>\1</b>", s, flags=re.M) + "</pre>"

def out(s):
    s = re.sub(r"^( *)(DIVERGED|BROKE|REFUSED|diverged|unreached|unjudged|unperceived)(?=  )", r'\1<span class="hot">\2</span>', esc(s), flags=re.M)
    return "<pre>" + re.sub(r"^(&gt; .*)$", r"<b>\1</b>", re.sub(r"\b(KEPT)\b", r"<i>\1</i>", s), flags=re.M) + "</pre>"

sheet = lambda *parts: '<div class="sheet">' + "".join(parts) + "</div>"
lab = lambda t: f'<p class="lab">{t}</p>'
cmd = lambda s: f'<pre class="cmd">{esc(s)}</pre>'
ul = lambda *x: "<ul>" + "".join(f"<li>{i}</li>" for i in x) + "</ul>"
sec = lambda title, *body, cls="": f'<section class="{cls}"><div class="w"><h2>{title}</h2>' + "".join(body) + "</div></section>"
prose = lambda *x: '<div class="prose">' + "".join(x) + "</div>"
p = lambda *x: "".join(f"<p>{i}</p>" for i in x)
first = lambda title, lede, *more: f'<section class="first"><div class="w"><h1>{title}</h1><p class="lede">{lede}</p>' + "".join(more) + "</div></section>"
MAP = '<div class="map"><div class="ask" id="ask"><span>Follow a test:</span></div><svg id="map" role="group" aria-label="A small shop written in Python: its nine functions and the calls between them"></svg><p class="say" id="say" aria-live="polite"></p></div>'

MENU = [("Why", [("index", "Why"), ("campaigns", "Campaigns")]),
        ("How", [("verdicts", "Verdicts"), ("change", "Changes"), ("repeat", "Repeats"), ("grades", "Grades")]),
        ("Gate", [("gate", "The gate")]),
        ("Languages", [("haro", "Haro"), ("python", "Python"), ("rust", "Rust")]),
        ("Start", [("start", "Download"), ("book", "Book")])]

TEST = (BOOK / "examples/first-test/prices_narrated.haro").read_text(encoding="utf-8").replace("\r", "").split("\n\n", 1)[1].strip()
GRADES = [("named", "The function is in the graph, and no test runs it."), ("observed", "A test runs it, and a claim of that test was wrong or never checked."),
          ("exemplified", "A test that ended well runs it, on its examples."), ("generalised", "A claim held on many inputs that Testoor chose."),
          ("exhausted", "A claim held on every input inside a limit that you state."), ("proved", "Haro's checker proved the claim for every input, by reading the code.")]
PAGES = {}

PAGES["index"] = ("Testoor: every test is a tour of your program", "Testoor runs the tests you have and says exactly what happened: which results are right, which functions no test has visited, and which tests your last change concerns.",
 f'<section class="hero"><div class="w"><div><h1>Every test<br>is <em>a tour</em> of<br>your program</h1><p class="lede">Testoor runs the tests you have and says exactly what happened: which results are right, which functions no test has visited, and which tests your last change concerns.</p><div class="acts"><a class="btn" href="start.html">Download Testoor</a><a class="btn two" href="book.html">Read the book</a></div></div><img src="assets/testour.webp" width="1240" height="1133" alt="A street of Testour in watercolour: blue doors, a minaret, and a stall of pomegranates"></div></section>'
 + sec("Follow a test through the town", prose(p("Here is a small shop written in Python. Each star is a function, and each road is a call from one function to another. A test is a tour: it starts somewhere and visits some of them.")), MAP)
 + sec("It says exactly what happened", prose(p("Many tools would call this test one failure. Testoor reads each claim on its own.")),
       sheet(lab("A test, in Haro"), haro(TEST), "<p>Three results are right. The fourth was never checked, because the program stopped before it. Testoor says so, and names it.</p>",
             '<ul class="verd"><li class="ok">their total is 20</li><li class="ok">their largest is 10</li><li class="ok">its total is 0</li><li class="no">its largest is 0 <span>never reached</span></li></ul>'))
 + '<section><div class="w two-col"><svg id="clock" viewBox="0 0 400 400" role="img" aria-label="A clock whose hands and numbers turn the other way round, and which tells the right time"></svg><div class="prose"><h2>A clock that turns the other way, and is right</h2>'
 + p('Testoor is named after Testour, a village in the north of Tunisia. The clock of its Great Mosque turns backwards and tells the right time. This one does too: it is <strong id="now">that time</strong> where you are.', "Testoor does the same with a program. It goes back over a run, function by function, and tells you what was true. And when a test depends on the time or on chance, it makes the same run happen again.") + "</div></div></section>"
 + '<section class="arch"><div class="w"><h2>When AI agents write the code</h2><div class="prose">' + p("An agent can propose more changes in an hour than a person can read. So each change needs evidence, and the evidence comes from tests.", "Testoor belongs to Softanza, a platform for making governed software. In Softanza's way of programming, a change passes a gate before it is kept, and Testoor gives the gate its evidence.") + '<div class="acts"><a class="btn" href="gate.html">See a change at the gate</a></div></div></div></section>')

PAGES["verdicts"] = ("Five verdicts", "Passed and failed are too few words. Testoor gives each claim of a test one of five verdicts.",
 first("Five verdicts, not two", "A test makes claims: each one is a result that it expects. “Passed” and “failed” are too few words for what can happen to a claim, so Testoor has five.",
   prose("<h3>What each one means</h3>", ul("<b>kept</b>: the result was right.", "<b>diverged</b>: the result was different from the one expected.", "<b>unreached</b>: the test stopped before it checked this claim.", "<b>unjudged</b>: the test went past the claim without checking it.", "<b>unperceived</b>: only a person can say, by looking or listening.")))
 + sec("All five in one run", prose(p("Two tests hold six claims. Two are right, and each of the four others has its own story.")), sheet(out(run(13, "testoor walk verdicts --prose"))))
 + sec("When a result is different", prose(p("The program may be wrong, or the test may be. Testoor shows what was expected and what it got, and you decide which one to correct.")),
       sheet(out(readme("rust/cargo-testoor/README.md", "KEPT")))))

PAGES["change"] = ("After a change", "Testoor remembers the functions that each test ran, and chooses the tests that a change concerns.",
 first("After a change, run the tests it concerns", "Testoor remembers the functions that each test ran. When you change one, it gives you the tests that passed through it, and the others can wait.", MAP)
 + sec("Three commands", prose(p("Record one run on the code you start from. Change the program. Then ask.")),
       cmd("testoor run tours.json --json > run.json"), cmd("git diff main > change.diff"), cmd("testoor impact program.graph.json --diff change.diff --logbook run.json --list"),
       prose(p("The answer is a list of test files, one on each line, ready to run.")))
 + sec("When every test runs again", prose(p("Some changes can reach any test, and Testoor then selects them all:"), ul("code that runs when a file is loaded, such as a constant or a decorator;", "the fixtures that tests share, and the project's settings;", "in Python, a function that you remove, since a file that imports it no longer loads."), p("A test file whose record is not complete is run again at every change.")))
 + sec("Checked change by change", prose(p("We changed the code of three public libraries, one change at a time, and ran every test after each. Every group of tests whose results changed was on Testoor's list."), ul("<b>click</b>, in Python: 158 changes;", "<b>semver</b> and <b>bytes</b>, in Rust: 81 changes."))))

PAGES["repeat"] = ("The same run, twice", "A test that depends on the time or on chance can pass today and fail tomorrow. With Testoor the test sets both.",
 first("The same run, twice", "A test that depends on the time or on chance can pass today and fail tomorrow. With Testoor, the test itself says what time it is and which random numbers will come.")
 + sec("A clock that the test holds still", prose(p("This program writes the time on each throw of the dice. The test stops the clock at 1000 milliseconds, so the result is the same today and next year.")),
       sheet(lab("The test, in Haro"), haro(saved(23, "clock/stamp_narrated.haro")) , lab("What Testoor says"), out(run(23, "testoor walk clock --prose"))))
 + sec("What the test can set", prose(ul("<b>The clock</b>: held still, moved by steps, or made to jump forward.", "<b>The random numbers</b>: they start from one number, called the seed. Testoor prints the seed of each run, so you can ask for the same run again.", "<b>The interruptions</b>: a worker that stops in the middle of its work, at the moment that the test chooses."), p("In a program written in Haro, Testoor also lists the functions that read the time or chance, so none is forgotten."))))

widths = ["40px", "96px", "152px", "208px", "264px", "320px"]; colours = ["#dccfb9", "#e7b27d", "#dd8453", "#cf5636", "#5b8fbf", "#0a5aa3"]
PAGES["grades"] = ("Six grades", "Each function gets a grade that says how strong the evidence for it is.",
 first("Six grades of evidence", "A number such as “80% covered” says that a line ran, never that its result was right. Testoor gives each function a grade that says how strong the evidence for it is.",
   '<ol class="steps">' + "".join(f'<li style="--s:{w};--c:{c}"><div><b>{n}</b>{t}</div></li>' for w, c, (n, t) in zip(widths, colours, GRADES)) + "</ol>")
 + sec("Ask for more where a mistake costs more", prose(p("You do not need the highest grade everywhere. Ask for it on the code that handles money, and accept a lower one on the text of a menu."), p("The first three grades come from any test, in any language. The next two ask for a claim tried on many inputs. The last one comes from Haro."))))

PAGES["gate"] = ("The gate", "In Softanza's way of programming, a change passes a gate before it is kept, and Testoor gives the gate its evidence.",
 first("No change without its evidence", "Refinement-Oriented Programming is Softanza's proposal for the time when AI agents write much of the code. A change is written down with its author and its reason, and it passes a gate before it is kept.")
 + sec("A change that is kept", prose(p("A bank's system asks to raise a ceiling from 5,000,000 to 9,000,000. The gate checks the rules, finds the functions that read this value, runs the test that concerns them, and keeps the change. It also writes the change that would undo it.")), sheet(out(run(43, "testoor gate ledger_court.haro ledger/bank.ledger ledger/ceiling_external.rfn"))))
 + sec("What the gate asks of an agent", prose(ul("The more a mistake would cost, the stronger the evidence that the gate asks for.", "It asks more of an agent than of a person whom the team trusts.", "When an agent removes a claim, or rewrites it so that the tests pass, the record shows which one."), p("Haro, Softanza's language, makes this a rule of the language: a change to a declared value has no other way in.")), '<div class="acts"><a class="btn" href="haro.html">Testoor with Haro</a></div>'))

PAGES["haro"] = ("Haro", "In a program written in Haro, Testoor reads the program itself and does the most.",
 first("In Haro, Testoor does the most", "Haro is Softanza's programming language. Testoor reads a Haro program itself, so it needs no plug-in, and it can answer questions that it cannot ask of other languages.",
   cmd("testoor walk my-tests --prose"))
 + sec("Four lines are a test", sheet(lab("The test"), haro(saved(9, "my-test/my_narrated.haro").replace(", 16)", ", 15)") if ", 16)" in saved(9, "my-test/my_narrated.haro") else saved(9, "my-test/my_narrated.haro")), lab("What Testoor says"), out(run(9, "testoor walk my-test --prose"))))
 + sec("What Testoor adds for Haro", prose(ul("It draws the graph of the program by itself, with every call.", "It names a claim that the run never reached, by its own words, because it read the test before running it.", "It puts mistakes into a copy of the program, one at a time, and lists those that no test noticed.", "It tries a claim on hundreds of inputs, and shows the smallest one that breaks it.", "It lists the functions that read the time or chance.", "It gives the gate its evidence."))))

def piece(path, begins, ends):
    """The lines of a file of Testoor's own checks, from one that begins so to one that begins so: a test that runs there."""
    lines = (TT / path).read_text(encoding="utf-8").replace("\r", "").split("\n")
    a = next((i for i, l in enumerate(lines) if l.strip().startswith(begins)), None)
    b = next((i for i in range(a, len(lines)) if lines[i].strip().startswith(ends)), None) if a is not None else None
    if b is None: sys.exit(f"build: {path} holds no piece from {begins!r} to {ends!r}")
    cut = len(lines[a]) - len(lines[a].lstrip())
    return "\n".join(l[cut:] for l in lines[a:b + 1])
code = lambda s: "<pre>" + esc(s) + "</pre>"
NOTICE = ul("<b>killed</b>: a test failed, so your tests notice.", "<b>survived</b>: every test passed. The function is run by a test, and no test checks it.", "<b>unreached</b> or <b>unjudged</b>: Testoor could not say, and gives the reason.")

PAGES["python"] = ("Python", "Testoor runs your pytest tests as they are.",
 first("Your pytest tests, as they are", "A plug-in for pytest prints what Testoor needs. You change no test, and every other run of pytest stays as it was.",
   prose("<h3>Install</h3>"), cmd(readme("python/README.md", "pip install")), prose("<h3>Run</h3>"), cmd(readme("python/README.md", "python -m pytest_testoor manifest tests > tours.json\ntestoor run tours.json --prose")),
   sheet(out(readme("python/README.md", "KEPT"))))
 + sec("What it sees", prose(ul("<b>Every thread.</b> A route that a test client serves on another thread, as FastAPI's does, is recorded too.", "<b>From the first import.</b> Code that only a fixture runs is part of the test's tour.", "<b>At no cost you can measure</b>, on Python 3.12 and later: one million calls take 0.05 second, with Testoor or without it.")))
 + sec("Find what no test runs", prose(p("One command lists the functions that no test ran, and says why. The classes that no test runs at all come first. Here is the beginning of its answer for click, a well-known library.")), cmd(readme("python/README.md", "python -m pytest_testoor untested")), sheet(code(readme("python/README.md", "testoor untested:"))))
 + sec("Would your tests notice?", prose(p("A test can run a function and check nothing of what it does. Testoor breaks each function that your tests ran, one at a time, in a copy of your project, and says what your tests did:"), NOTICE), cmd(readme("python/README.md", "python -m pytest_testoor mutate").removesuffix(" --out mutants.json")))
 + sec("Check a rule on many inputs", prose(p("You write what is true of every input, and Testoor makes the inputs. This rule says that a total is the sum of its numbers:")), sheet(lab("A rule"), code(piece("python/inputs_case/tests/test_rules.py", '@for_all("xs list 0..6 of int -5..5"', "assert"))),
       prose(p("The program under test loses a unit on each odd number. The rule fails, and Testoor makes the failing input simpler until one number is left:")), sheet(lab("What you read"), code(readme("python/README.md", "E       assert -4 == -3"))), prose(p("Such a test also runs under pytest alone.")))
 + sec("Ask which tests to run", prose(p("After a change, Testoor lists the test files that it concerns."), f'<div class="acts"><a class="btn" href="{REPO}/blob/main/python/README.md">The guide, step by step</a><a class="btn two" href="campaigns.html">See it on known libraries</a></div>')))

PAGES["rust"] = ("Rust", "Testoor runs a Rust project's tests, on a normal installation of Rust.",
 first("Your cargo tests, as they are", "A cargo command runs your project's tests with Testoor. Your files are never touched, and a normal installation of Rust is all it needs.",
   prose("<h3>Install</h3>"), cmd(readme("rust/cargo-testoor/README.md", "cargo install")), prose("<h3>Run</h3>"), cmd(readme("rust/cargo-testoor/README.md", "cargo testoor manifest --out tours.json\ntestoor run tours.json --prose")),
   sheet(out(readme("rust/cargo-testoor/README.md", "KEPT"))))
 + sec("What it records", prose(ul("Each module of tests is a tour, and so is each file of the folder <code>tests</code>.", "Every function that a tour runs is recorded, on every thread.", "When you change one test, only its own group is run again.")))
 + sec("Find what no test runs", prose(p("One command lists the functions that no test ran, and says why. Those that no test names come first. Here is the beginning of its answer for textwrap, a well-known library.")), cmd(readme("rust/cargo-testoor/README.md", "cargo testoor untested")), sheet(code(readme("rust/cargo-testoor/README.md", "testoor untested:"))))
 + sec("Would your tests notice?", prose(p("A test can run a function and check nothing of what it does. Testoor stops each function that your tests ran, one at a time, and says what your tests did:"), NOTICE, p("Nothing is built again. On textwrap, the 45 tested functions took 0.8 second, and its tests noticed them all.")), cmd(readme("rust/cargo-testoor/README.md", "cargo testoor mutate").removesuffix(" --out mutants.json")))
 + sec("Check a rule on many inputs", prose(p("You write what is true of every input, and the inputs are made for you. The function <code>half_and_back</code> halves each number, doubles it again, and adds them up. The rule says that nothing is lost on the way:")), sheet(lab("A rule"), code("#[test]\n" + piece("rust/cargo-testoor/rules_case/src/lib.rs", "fn adds_up()", "});") + "\n}")),
       prose(p("An odd number loses a unit when it is halved. The rule fails, and the failing input is made simpler until one number is left:")), sheet(lab("What you read"), code(readme("rust/testoor-inputs/README.md", "assertion `left == right` failed"))), prose(p(f'The rules are a small crate of their own, <a href="{REPO}/blob/main/rust/testoor-inputs/README.md" style="white-space:nowrap">testoor-inputs</a>, and they run under <code>cargo test</code> alone.')))
 + sec("Ask which tests to run", prose(p("After a change, Testoor lists the tours that it concerns."), f'<div class="acts"><a class="btn" href="{REPO}/blob/main/rust/cargo-testoor/README.md">The guide, step by step</a><a class="btn two" href="campaigns.html">See it on known libraries</a></div>')))

FILES = [("Windows", "x86_64-windows.zip", "most computers with Windows"), ("Linux", "x86_64-linux.tar.gz", "most computers with Linux"), ("Linux on ARM", "aarch64-linux.tar.gz", "64-bit ARM"), ("Mac with Apple silicon", "aarch64-macos.tar.gz", "M1 and later"), ("Mac with Intel", "x86_64-macos.tar.gz", "older Macs")]
PAGES["start"] = ("Download", "One program for Windows, Linux and macOS, with nothing else to install.",
 first("Download Testoor", f"Version {VERSION}. One program, with nothing else to install. Free, under the MIT licence.",
   prose("<h3>Choose your system</h3>", ul(*[f'<a href="{DL}{f}">{n}</a>, {t}' for n, f, t in FILES]), p(f'Unpack the file and put <b>testoor</b> on your path, the list of folders where your system looks for programs. The <a href="{REPO}#install">installation page</a> gives the commands for each system.'), "<h3>Check it</h3>"), cmd("testoor version"))
 + sec("Then choose your language", prose(ul('<a href="python.html">Python</a>: run your pytest tests as they are.', '<a href="rust.html">Rust</a>: run your cargo tests as they are.', '<a href="haro.html">Haro</a>: write a test of four lines.'))))
PAGES["book"] = ("The books", "Testoor in two books by Mansour Ayouni: a short book to begin with, and the full book.",
 f'<section class="first"><div class="w two-col"><img class="book-cover" src="assets/cover-short.webp" width="460" height="602" alt="The cover of Testoor, the short book"><div class="prose"><h1>Start with the short book</h1><p class="lede">From a first test to a change that you can trust, in 21 short chapters.</p><p>Its examples are small programs in Python, Haro and Rust. Each chapter ends with what to remember and an exercise.</p><div class="acts"><a class="btn" href="{SHORT}en/">Read it online</a><a class="btn two" href="{SHORT}book.pdf">Get the PDF</a></div></div></div></section>'
 + sec("Then the full book", prose(p("Testoor: Testing for Refinement-Oriented Programming, by Mansour Ayouni, is the fifth of the AYOUNI books. Its 52 chapters explain each idea in depth."), f'<div class="acts"><a class="btn" href="{READER}">Read it online</a><a class="btn two" href="https://mayouni.github.io/ayouni/books/testoor/book.pdf">Get the PDF</a></div>'))
 + sec("Seven principles in both", prose(ul("Read the tests, do not rewrite them.", "Say exactly what happened.", "See the program as a graph.", "Write down what changes between two runs.", "Grade the evidence.", "Test the tests.", "Keep a person's verdict."), p("Every command in the two books was run when the book was made. Both are free to read. Each page is a draft until its author has read it."))))

CAMPS = "https://github.com/mayouni/testoor-campaigns"
def campaign(folder):
    """A campaign's figures, read from its record, and a function that gives the block of its page that begins with a command."""
    import json
    figures = json.loads((CAMP / "campaigns" / folder / "records/summary.json").read_text(encoding="utf-8"))
    text = (CAMP / "campaigns" / folder / "README.md").read_text(encoding="utf-8").replace("\r", "")
    def shown(begins):
        for b in re.findall(r"(?ms)^```\n(.*?)^```", text):
            if b.startswith(begins): return "<pre>" + re.sub(r"^(&gt; .*)$", r"<b>\1</b>", esc(b.rstrip("\n")), flags=re.M) + "</pre>"
        sys.exit(f"build: the page of campaign {folder} shows no block that begins {begins!r}")
    return figures, shown
C1, show1 = campaign("001-click-8.5.1"); C2, show2 = campaign("002-boltons"); C3, show3 = campaign("003-textwrap"); C4, _ = campaign("004-xmltodict")
figures = lambda c, tool="pytest": ul(f"<b>{c['claims_kept']:,}</b> checks of the library's own tests pass under Testoor, as they do under {tool}.", f"<b>{c['run_by_no_test']}</b> of its {c['functions']} functions {'is' if c['run_by_no_test'] == 1 else 'are'} run by no test.", f"<b>{c['noticed']}</b> of the {c['broken_on_purpose']} functions that we broke on purpose made a test fail.")
PAGES["campaigns"] = ("Campaigns", "In a campaign, an AI agent studies a well-known library with Testoor, and Testoor judges every run.",
 first("Testoor at work on known libraries", "In a campaign, an AI agent studies a well-known library with Testoor. Testoor runs the library's tests, shows where they do not look, and judges every run.")
 + sec("How a campaign works", prose(ul("Testoor runs the library's own tests, with no change to them.", "It lists the functions that no test runs.", "We break each tested function on purpose, one at a time, and see whether a test fails.", "The agent studies the places that are left against the library's own documentation, and writes a short program for each finding."), p("A campaign documents and learns. What it finds stays in a public record, with the program that shows it.")))
 + sec("Campaign 1: click", prose(p("click is one of the most used Python libraries for command-line programs, and its tests are careful."), figures(C1), p("One class of click's public interface, the command collection, had no test at all. The finding was one method away: when you mistype a command, click suggests the right name on a plain group, and gives no suggestion on a collection.")), sheet(lab("What click answers to a mistyped command"), show1("> python repro/suggestion.py")))
 + sec("Campaign 2: boltons", prose(p("boltons is a collection of small utilities for Python: ordered sets, dictionaries with several values for a key, statistics, tracebacks."), figures(C2), p("Four defects were found, all of them in functions that no test runs. Three were already known to boltons. The fourth is new. A traceback is the list of calls that Python prints when an error stops a program. boltons saves one as plain data, and the object that it reads back can be neither saved again nor printed.")), sheet(lab("A traceback, saved and read back"), show2("> python repro/traceback_from_dict.py")))
 + sec("Campaign 3: textwrap", prose(p("textwrap is a Rust library that breaks a text into lines of a given width. Programs that write help pages in a terminal use it."), figures(C3, "cargo"), p("Here the untested functions gave no lead, so the agent checked the rules of the documentation on 400,000 random texts. The finding: when the text itself has a line break, a line can come out wider than the width that was asked. Four other defects were found, all already known to textwrap.")), sheet(lab("Lines of width 12, one of them 13 wide"), show3("> cargo run --example wide_line")))
 + sec("Campaign 4: xmltodict", prose(p("xmltodict turns an XML document into a Python dictionary, and back."), figures(C4), p(f"The promises of its guide were written as rules, and Testoor checked them on many small documents: <b>{C4['rules_held']}</b> rules hold on {C4['documents']:,} documents. Five more are false, and xmltodict already has a repair waiting for each. The same campaign showed a defect in Testoor itself. It is repaired since version 3.7.3.")))
 + sec("What the four campaigns say", prose(ul("The four libraries are well tested: a function broken on purpose made a test fail almost every time.", "In click and boltons, the list of functions that no test runs led to every defect. Testoor writes that list.", "In textwrap, the defect was in a function that many tests run, and random inputs found the combination that no test had tried.", "In xmltodict, 29 rules of 34 hold: a campaign also shows how well a library is made.")))
 + sec("Testoor learns from each campaign", prose(p(f"Each campaign ends with a list of what Testoor does next: {C1['lessons'] + C2['lessons'] + C3['lessons'] + C4['lessons']} improvements so far. Two of them are in your hands, in Python and in Rust: Testoor breaks each tested function in turn and names those that no test checks, and it checks a rule on many inputs and gives you the simplest one that breaks it."), f'<div class="acts"><a class="btn" href="{CAMPS}">Read the full records</a><a class="btn two" href="{CAMPS}/blob/main/LESSONS.md">What Testoor learned</a><a class="btn two" href="{REPO}/tree/main/python#would-your-tests-notice">Try it on your program</a></div>')))

def page(slug):
    title, about, body = PAGES[slug]; part = next(m for m in MENU if slug in dict(m[1]))
    cur = lambda x: ' aria-current="page"' if x else ""
    menu = "".join(f'<a href="{pp[0][0]}.html"{cur(n == part[0])}>{n}</a>' for n, pp in MENU)
    band = "" if len(part[1]) < 2 else '<div class="band"><nav class="w sub-menu" aria-label="Pages of this part" style="margin:0 auto"><span style="display:contents">' + "".join(f'<a href="{s}.html"{cur(s == slug)}>{n}</a>' for s, n in part[1]) + "</span></nav></div>"
    name = title if slug == "index" else f"{title} · Testoor"
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(name)}</title><meta name="description" content="{html.escape(about)}">
<meta property="og:title" content="{html.escape(name)}"><meta property="og:description" content="{html.escape(about)}"><meta property="og:image" content="https://mayouni.github.io/testoor-site/assets/testour.webp">
<link rel="icon" href="assets/star.svg" type="image/svg+xml"><link rel="stylesheet" href="assets/testoor.css"></head><body><a class="skip" href="#main">To the page</a>
<header class="top"><div class="w bar"><a class="brand" href="index.html">Testoor</a><nav class="menu" aria-label="Main">{menu}</nav><a class="btn" href="start.html">Download</a></div>{band}</header>
<main id="main">{body}</main>
<footer><div class="w"><p>Testoor is a <a href="{SOFTANZA}">Softanza</a> project. © 2020–<span id="year">2026</span> Mansour Ayouni. Released under the <a href="{REPO}/blob/main/LICENSE">MIT licence</a>.</p></div></footer>
<script src="assets/map-data.js"></script><script src="assets/testoor.js"></script><script>document.getElementById("year").textContent=new Date().getFullYear()</script></body></html>
'''.replace('href="index.html"', 'href="./"')

def map_answers():
    """Testoor's answer for each function of the map: which test files to run again when it changes."""
    import json, os, subprocess
    ask = {"post": "routes.Client.post", "route": "routes.post_order", "create": "orders.create_order", "total": "orders.total", "eta1": "orders.estimate_eta",
           "eta2": "routes.estimate_eta", "set": "config.load_settings", "app": "app.make_app", "allow": "limiter.Limiter.allow"}
    said = {}
    for k, f in ask.items():
        r = subprocess.run([os.environ["TESTOOR"], "impact", str(ROOT / "data/shop.graph.json"), "--changed", "shop." + f, "--logbook", str(ROOT / "data/shop.run.json"), "--list"], capture_output=True, text=True)
        said[k] = [x.strip().rsplit("/", 1)[-1] for x in r.stdout.splitlines() if x.strip()] or sys.exit(f"build: testoor impact gave no test for {f}: {r.stderr}")
    return "// Written by tools/build.py: the test files that `testoor impact` selects when each function changes.\nvar RUNS=" + json.dumps(said) + ";\n"

def pictures():
    from PIL import Image
    for src, w, name in ((BOOK / "assets/cover/source/testour.webp", 1240, "testour"), (BOOK / "short/assets/cover/cover.png", 460, "cover-short")):
        i = Image.open(src).convert("RGB"); i.resize((w, i.height * w // i.width), Image.LANCZOS).save(ROOT / f"assets/{name}.webp", "WEBP", quality=84)

for slug in PAGES:
    (ROOT / f"{slug}.html").write_text(page(slug), encoding="utf-8", newline="\n")
(ROOT / "assets/star.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -12 24 24"><g fill="#0a5aa3"><rect x="-8" y="-8" width="16" height="16"/><rect x="-8" y="-8" width="16" height="16" transform="rotate(45)"/></g></svg>\n', encoding="utf-8")
(ROOT / ".nojekyll").write_text("")
import os
if "TESTOOR" in os.environ: (ROOT / "assets/map-data.js").write_text(map_answers(), encoding="utf-8", newline="\n")
else: print("build: TESTOOR is not set, so the map keeps the answers of its last build")
pictures(); print(f"built {len(PAGES)} pages for Testoor {VERSION}")
