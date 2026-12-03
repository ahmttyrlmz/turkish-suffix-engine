# Turkish Suffix Engine

[![CI](https://github.com/ahmttyrlmz/turkish-suffix-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/ahmttyrlmz/turkish-suffix-engine/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**[Live playground](https://ahmttyrlmz.github.io/labs/morphology/)** · Choose the plural suffix and compare `kitap → kitaplar` with `saat → saatler`.

A Python library that inflects Turkish words by applying the actual rules of the language, and explains every step it takes.

Turkish is an agglutinative language: meaning is built by attaching suffixes to a root, and each suffix changes its sound depending on the word it is attached to. The same plural suffix appears as `-lar` in *kitaplar* (books) and `-ler` in *evler* (houses). This project implements those rules explicitly, so it can be used both as a tool and as a reference for people learning Turkish.

```python
>>> from turkish_suffix import inflect
>>> inflect("kitap", "plural", "locative")
'kitaplarda'          # in the books
>>> inflect("göz", "abstract", "agent")
'gözlükçü'            # optician (göz + lük + çü)
>>> inflect("İstanbul", "locative", proper=True)
"İstanbul'da"         # in Istanbul
```

## Features

The engine implements the following rules of Turkish grammar:

| Rule | Example |
|---|---|
| Two-way vowel harmony (a / e) | ev → ev**ler**, kız → kız**lar** |
| Four-way vowel harmony (ı / i / u / ü) | göz → göz**ü**, okul → okul**u** |
| Buffer consonants (y, n, s) | araba → araba**y**ı, araba**n**ın, araba**s**ı |
| Consonant assimilation (d → t, c → ç) | kitap → kitap**t**a, kitap**ç**ı |
| Consonant softening (p, ç, t, k → b, c, d, ğ) | kitap → kita**b**ı, çocuk → çocu**ğ**u, renk → ren**g**i |
| Pronominal n after third person possessives | evi → evi**n**de |
| Loanword exceptions | saat → saat**ler**, kalp → kal**bi** |
| Proper nouns (apostrophe, no softening) | Mehmet → Mehmet**'i** |

## Installation

```bash
git clone https://github.com/ahmttyrlmz/turkish-suffix-engine.git
cd turkish-suffix-engine
pip install -e .
```

## Usage

### Python

```python
from turkish_suffix import analyze, inflect

inflect("araba", "poss_3sg", "dative")   # 'arabasına' (to his/her car)

result = analyze("kitap", ["abstract", "poss_3sg", "locative"])
print(result.explain())
```

```text
kitap -> kitaplığında
  1. kitap + abstract = kitaplık (added '-lık')
       - Vowel harmony selects 'ı'.
  2. kitaplık + poss_3sg = kitaplığı (added '-ı')
       - Vowel harmony selects 'ı'.
       - Final 'k' softens to 'ğ' before a vowel.
  3. kitaplığı + locative = kitaplığında (added '-nda')
       - A pronominal 'n' is inserted after a third person possessive suffix.
       - Vowel harmony selects 'a'.
```

### Command line

```bash
turkish-suffix kitap plural locative            # kitaplarda
turkish-suffix Ankara dative --proper           # Ankara'ya
turkish-suffix çocuk accusative --explain       # step-by-step explanation
turkish-suffix --list                           # all available suffixes
```

## Available suffixes

| Name | Template | Meaning |
|---|---|---|
| `plural` | -lAr | plural |
| `accusative` | -(y)I | definite object |
| `dative` | -(y)A | to, towards |
| `locative` | -DA | in, at, on |
| `ablative` | -DAn | from |
| `genitive` | -(n)In | of |
| `poss_1sg` | -(I)m | my |
| `poss_2sg` | -(I)n | your (singular) |
| `poss_3sg` | -(s)I | his, her, its |
| `poss_1pl` | -(I)mIz | our |
| `poss_2pl` | -(I)nIz | your (plural) |
| `poss_3pl` | -lArI | their |
| `with` | -lI | having, with |
| `without` | -sIz | lacking, without |
| `agent` | -CI | person who does or sells something |
| `abstract` | -lIk | abstract noun, object for a purpose |

Templates use the notation found in Turkish grammar books: `A` is a two-way vowel, `I` a four-way vowel, `D` and `C` change after voiceless consonants, and a letter in parentheses is only used when needed to separate two vowels or two consonants.

## Project structure

```text
src/turkish_suffix/
├── phonology.py   vowels, consonants and harmony functions
├── lexicon.py     irregular words (loanwords, softening exceptions)
├── engine.py      suffix definitions and the inflection algorithm
└── __main__.py    command line interface
tests/             parametrised tests covering each rule
```

## Design decisions

- **Rules over word lists.** The engine derives every form from phonological rules. Word lists in `lexicon.py` are used only for genuine exceptions, and they are kept small and documented.
- **Explainability.** Each step records the rules it applied, which makes the library useful for learners and makes incorrect output easy to debug.
- **No dependencies.** The library uses only the Python standard library.

## Limitations

Turkish has more exceptions than any short list can cover. In particular, consonant softening in loanwords is not fully predictable, and verb conjugation is not yet supported.

## Running the tests

```bash
pip install -e ".[dev]"
pytest
```

## Contributing

Contributions are welcome. To add an irregular word, add it to the relevant list in `src/turkish_suffix/lexicon.py` together with a test case in `tests/test_engine.py`, and run `pytest` before opening a pull request.

## License

[MIT](LICENSE)
