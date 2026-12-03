# gh recap

**English** · [Türkçe](#türkçe)

A skill for **Claude Code** and **Codex** that turns your GitHub year into a card you can share.
Ask your agent for your GitHub recap and it builds the card on your computer. Public repositories
by default, private ones only if you ask.

## Requirements

- [GitHub CLI](https://cli.github.com), signed in with `gh auth login`
- Python 3 (standard library only)

## Install

**Claude Code**

```text
/plugin install gh-recap --marketplace emirkanacar/gh-recap
```

On older versions: `/plugin marketplace add emirkanacar/gh-recap`, then `/plugin install gh-recap@gh-recap`.

**Codex**

```bash
codex plugin marketplace add emirkanacar/gh-recap
codex plugin add gh-recap@gh-recap
```

**Both, as a plain skill with the skills CLI**

```bash
npx skills add emirkanacar/gh-recap
```

## Usage

Type **`/ghrecap`** in Claude Code (or **`$gh-recap`** in Codex). The agent asks which year and
whether to count private repositories, then builds the card; template, language and color are
switchable in the page. Answer right away to skip the questions: `/ghrecap 2025 private`.

Or just ask, for example:

- "Make my GitHub recap"
- "Show my 2025 on GitHub, private repos included"
- "GitHub yıl özetimi çıkar"

It takes 10–60 seconds and writes `gh-recap-<year>.html` to the current folder, then opens it.
The card has three designs (terminal, press, new year), English and Turkish, five accent colors
and a PNG download button. The file works offline.

You can also run the script yourself:

```bash
python3 skills/gh-recap/scripts/recap.py [--year 2025] [--private] [--lang en|tr] [--style terminal|press|newyear] [--accent sky] [--out FILE] [--json] [--no-open]
```

| option | what it does |
|---|---|
| `--private` | also count private repositories (as numbers only) |
| `--year 2025` | recap another year (default: this year) |
| `--lang tr` | card language (switchable in the page) |
| `--style press` | template the card opens with: `terminal`, `press` or `newyear` |
| `--accent sky` | accent color: `orange`, `lime`, `sky`, `violet` or `rose` |
| `--out FILE` | where to write the card |
| `--json` | print the stats as JSON instead of writing a card |
| `--no-open` | do not open the card in the browser |

## Privacy

Everything runs on your computer with your existing `gh` login. The script talks only to GitHub's API,
through `gh`, and downloads your avatar into the card. Nothing is uploaded, and there is no server.

The card holds totals only: contribution, commit, pull request and review counts, lines added and
removed, languages, busiest hours, days and months, a contribution heatmap, your username, display
name and avatar, and your 5 most active repositories. Private repositories appear as numbers only,
never by name. Source code, commit messages and your token never go into the card.

## Good to know

- Commits are counted on each repository's default branch.
- Organization repositories are included when your `gh` login can read them. SSO organizations may need `gh auth refresh`.
- Hours use your computer's time zone.

## License

MIT, see [LICENSE](LICENSE). The card bundles fonts under the SIL Open Font License and
html-to-image under the MIT License: see [`skills/gh-recap/assets/vendor/LICENSES.txt`](skills/gh-recap/assets/vendor/LICENSES.txt).

gh recap is an independent project, not affiliated with or endorsed by GitHub, Inc., Anthropic or OpenAI.
GitHub is a trademark of GitHub, Inc.

---

## Türkçe

**Claude Code** ve **Codex** için, GitHub yılını paylaşabileceğin bir karta dönüştüren bir skill.
Agent'ından GitHub özetini iste, kartı bilgisayarında oluştursun. Varsayılan olarak public repolar
sayılır, private repolar yalnızca sen istersen.

### Gereksinimler

- [GitHub CLI](https://cli.github.com), `gh auth login` ile giriş yapılmış olmalı
- Python 3 (yalnızca standart kütüphane)

### Kurulum

**Claude Code**

```text
/plugin install gh-recap --marketplace emirkanacar/gh-recap
```

Eski sürümlerde: önce `/plugin marketplace add emirkanacar/gh-recap`, sonra `/plugin install gh-recap@gh-recap`.

**Codex**

```bash
codex plugin marketplace add emirkanacar/gh-recap
codex plugin add gh-recap@gh-recap
```

**İkisi için, sade skill olarak skills CLI ile**

```bash
npx skills add emirkanacar/gh-recap
```

### Kullanım

Claude Code'da **`/ghrecap`** yaz (Codex'te **`$gh-recap`**). Agent hangi yılı istediğini
ve private repoların sayılıp sayılmayacağını sorar, sonra kartı oluşturur; şablon, dil ve renk
sayfada değiştirilebilir. Cevapları baştan verirsen soru gelmez: `/ghrecap 2025 private`.

Ya da doğrudan iste, örneğin:

- "GitHub yıl özetimi çıkar"
- "2025 yılımı GitHub'da göster, private repolar dahil"
- "Make my GitHub recap"

10–60 saniye sürer; mevcut klasöre `gh-recap-<yıl>.html` dosyasını yazar ve açar. Kartta üç tasarım
(terminal, gazete, yılbaşı), Türkçe ve İngilizce, beş vurgu rengi ve PNG indirme düğmesi var.
Dosya internetsiz de çalışır.

Betiği kendin de çalıştırabilirsin:

```bash
python3 skills/gh-recap/scripts/recap.py [--year 2025] [--private] [--lang en|tr] [--style terminal|press|newyear] [--accent sky] [--out DOSYA] [--json] [--no-open]
```

| seçenek | ne yapar |
|---|---|
| `--private` | private repoları da sayar (yalnızca sayı olarak) |
| `--year 2025` | başka bir yılı özetler (varsayılan: bu yıl) |
| `--lang tr` | kart dili (sayfada değiştirilebilir) |
| `--style press` | kartın açılacağı şablon: `terminal`, `press` (gazete) veya `newyear` (yılbaşı) |
| `--accent sky` | vurgu rengi: `orange`, `lime`, `sky`, `violet` veya `rose` |
| `--out DOSYA` | kartın yazılacağı yer |
| `--json` | kart yerine istatistikleri JSON olarak yazar |
| `--no-open` | kartı tarayıcıda açmaz |

### Gizlilik

Her şey mevcut `gh` girişinle bilgisayarında çalışır. Betik yalnızca `gh` üzerinden GitHub API'siyle
konuşur ve profil fotoğrafını karta indirir. Hiçbir şey yüklenmez, sunucu yoktur.

Kartta yalnızca toplamlar bulunur: katkı, commit, pull request ve review sayıları, eklenen ve silinen
satırlar, diller, en yoğun saatler, günler ve aylar, katkı ısı haritası, kullanıcı adın, görünen adın,
profil fotoğrafın ve en aktif 5 repon. Private repolar adıyla değil, yalnızca sayıyla görünür.
Kaynak kod, commit mesajları ve token'ın karta asla girmez.

### Bilmekte fayda var

- Commit'ler her reponun varsayılan branch'inde sayılır.
- Organizasyon repoları, `gh` girişin onları okuyabiliyorsa dahil edilir. SSO kullanan organizasyonlar için `gh auth refresh` gerekebilir.
- Saatler bilgisayarının saat dilimine göredir.

### Lisans

MIT, bkz. [LICENSE](LICENSE). Kart, SIL Open Font License ile lisanslı fontları ve MIT lisanslı
html-to-image kütüphanesini içerir: bkz. [`skills/gh-recap/assets/vendor/LICENSES.txt`](skills/gh-recap/assets/vendor/LICENSES.txt).

gh recap bağımsız bir projedir; GitHub, Inc., Anthropic veya OpenAI ile bağlantılı değildir ve onlar tarafından desteklenmez.
GitHub, GitHub, Inc.'in ticari markasıdır.
