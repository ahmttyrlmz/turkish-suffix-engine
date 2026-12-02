import pytest

from turkish_suffix import analyze, inflect
from turkish_suffix.__main__ import main


@pytest.mark.parametrize(
    "word, suffixes, expected",
    [
        # Two-way and four-way vowel harmony
        ("ev", ["plural"], "evler"),
        ("kız", ["plural"], "kızlar"),
        ("göz", ["accusative"], "gözü"),
        ("okul", ["accusative"], "okulu"),
        ("ev", ["accusative"], "evi"),
        ("kız", ["accusative"], "kızı"),
        # Buffer consonants after vowels
        ("araba", ["accusative"], "arabayı"),
        ("araba", ["dative"], "arabaya"),
        ("araba", ["genitive"], "arabanın"),
        ("araba", ["poss_3sg"], "arabası"),
        ("kedi", ["genitive"], "kedinin"),
        # Connecting vowels after consonants
        ("ev", ["poss_1sg"], "evim"),
        ("ev", ["poss_2sg"], "evin"),
        ("ev", ["poss_1pl"], "evimiz"),
        ("ev", ["poss_2pl"], "eviniz"),
        ("ev", ["poss_3pl"], "evleri"),
        ("araba", ["poss_1sg"], "arabam"),
        # Consonant assimilation: d -> t, c -> ç
        ("kitap", ["locative"], "kitapta"),
        ("kitap", ["ablative"], "kitaptan"),
        ("ev", ["ablative"], "evden"),
        ("kitap", ["agent"], "kitapçı"),
        ("yol", ["agent"], "yolcu"),
        ("süt", ["agent"], "sütçü"),
        ("iş", ["agent"], "işçi"),
        # Consonant softening
        ("kitap", ["accusative"], "kitabı"),
        ("kitap", ["dative"], "kitaba"),
        ("kitap", ["genitive"], "kitabın"),
        ("kitap", ["poss_1sg"], "kitabım"),
        ("ağaç", ["dative"], "ağaca"),
        ("ağaç", ["locative"], "ağaçta"),
        ("çocuk", ["accusative"], "çocuğu"),
        ("renk", ["accusative"], "rengi"),
        ("kanat", ["accusative"], "kanadı"),
        ("gök", ["accusative"], "göğü"),
        # Words that do not soften
        ("top", ["accusative"], "topu"),
        ("at", ["accusative"], "atı"),
        ("sepet", ["accusative"], "sepeti"),
        ("hukuk", ["accusative"], "hukuku"),
        # Loanwords with front harmony
        ("saat", ["plural"], "saatler"),
        ("saat", ["accusative"], "saati"),
        ("saat", ["locative"], "saatte"),
        ("kalp", ["accusative"], "kalbi"),
        ("kalp", ["plural"], "kalpler"),
        ("rol", ["accusative"], "rolü"),
        # Chains of suffixes
        ("kitap", ["plural", "locative"], "kitaplarda"),
        ("göz", ["abstract", "agent"], "gözlükçü"),
        ("kitap", ["abstract", "poss_3sg"], "kitaplığı"),
        ("şeker", ["without"], "şekersiz"),
        ("şeker", ["with"], "şekerli"),
        ("ev", ["plural", "poss_1pl", "ablative"], "evlerimizden"),
        # Pronominal n after third person possessive
        ("ev", ["poss_3sg", "locative"], "evinde"),
        ("ev", ["poss_3sg", "accusative"], "evini"),
        ("araba", ["poss_3sg", "dative"], "arabasına"),
        ("kitap", ["poss_3pl", "ablative"], "kitaplarından"),
        ("ev", ["poss_3sg", "genitive"], "evinin"),
    ],
)
def test_inflect(word, suffixes, expected):
    assert inflect(word, *suffixes) == expected


@pytest.mark.parametrize(
    "word, suffixes, expected",
    [
        ("Mehmet", ["accusative"], "Mehmet'i"),
        ("İstanbul", ["locative"], "İstanbul'da"),
        ("Ankara", ["dative"], "Ankara'ya"),
        ("Ahmet", ["genitive"], "Ahmet'in"),
        ("Ayşe", ["genitive"], "Ayşe'nin"),
        ("Türkiye", ["ablative"], "Türkiye'den"),
    ],
)
def test_proper_nouns(word, suffixes, expected):
    assert inflect(word, *suffixes, proper=True) == expected


def test_turkish_capital_letters_are_lowercased_correctly():
    assert inflect("KIZ", "plural") == "kızlar"
    assert inflect("İŞ", "agent") == "işçi"


def test_no_suffixes_returns_word():
    assert inflect("Kitap") == "kitap"


def test_analyze_records_each_step():
    result = analyze("kitap", ["plural", "locative"])
    assert [step.after for step in result.steps] == ["kitaplar", "kitaplarda"]
    assert "kitap -> kitaplarda" in result.explain()


def test_softening_is_explained():
    rules = analyze("kitap", ["accusative"]).steps[0].rules
    assert any("softens" in rule for rule in rules)


@pytest.mark.parametrize("word", ["", "hello world", "123", "krş"])
def test_invalid_words_are_rejected(word):
    with pytest.raises(ValueError):
        inflect(word, "plural")


def test_unknown_suffix_is_rejected():
    with pytest.raises(ValueError, match="Unknown suffix"):
        inflect("ev", "superlative")


def test_cli(capsys):
    assert main(["kitap", "plural", "locative"]) == 0
    assert capsys.readouterr().out.strip() == "kitaplarda"


def test_cli_error(capsys):
    assert main(["ev", "superlative"]) == 1
    assert "Unknown suffix" in capsys.readouterr().err


def test_proper_noun_steps_preserve_apostrophe():
    result = analyze("Ankara", ["poss_3sg", "locative"], proper=True)
    assert result.steps[1].before == result.steps[0].after
