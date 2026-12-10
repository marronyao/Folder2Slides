# Folder2Slides

Turn numbered chapter folders and mixed local files into an editable PowerPoint presentation. Folder2Slides is an agent skill with installation guides for **ChatGPT / Codex**, **Claude Code**, and **DeepSeek Harness**, using local filesystem and command execution tools.

Folder2Slides 可將編號資料夾中的文字、PDF 和圖片整理成可編輯的 PowerPoint 簡報。本技能透過本機檔案系統和命令列運作，並提供 ChatGPT / Codex、Claude Code 和 DeepSeek Harness 的安裝說明。

Provide a working-folder path, organize materials into numbered chapter folders, and optionally add text instructions. The agent reads the sources, plans the slides, and saves a `.pptx` directly in the working folder.

將素材依章節放進編號資料夾，再把工作資料夾的路徑交給代理程式。你也可以附上文字指示。代理程式會閱讀素材、規劃投影片，並將 `.pptx` 直接存入工作資料夾。

## Features｜功能

- Recognizes names such as `1`, `01`, `Slide_2`, `Chapter-3 Background`, `Section_4`, and `Module_10`.
- Sorts chapters numerically: `1, 2, 10`.
- Treats each folder as a chapter that can contain multiple slides.
- Groups related files by topic and narrative purpose; a slide may combine sources, and a source may span slides.
- Accounts for every material with slide assignments or a documented reason for retaining it only as reference or excluding it.
- Reads optional overall and chapter-specific instructions.
- Supports TXT, Markdown, PDF, PNG, JPG/JPEG, SVG, and TIF/TIFF materials.
- Produces native editable PowerPoint text and layout objects, with sources in speaker notes.
- Handles multi-frame TIFF files through explicit frame selection.
- Preserves source files and refuses to overwrite an existing output presentation.

- 辨識 `1`、`01`、`Slide_2`、`Chapter-3 Background`、`Section_4` 和 `Module_10` 等名稱，依數值排序，例如 `1, 2, 10`。
- 每個資料夾代表一章，可包含多張投影片。內容依主題和敘事需要編排，一張投影片可整合多份素材，同一份素材也可用於多張投影片。
- 每份素材都會記錄用途，包括用在哪些投影片，以及僅供參考或略過的原因。
- 可分別指定整份簡報與各章節的要求。支援 TXT、Markdown、PDF、PNG、JPG/JPEG、SVG 和 TIF/TIFF，多影格 TIFF 可指定影格。
- 文字和版面元素可在 PowerPoint 中編輯，來源列於演講者備忘稿。原始檔案會保留，已有的簡報不會被覆寫。

**This is an agent workflow, not a standalone document summarizer.** The host model reads the materials and authors a structured slide plan. The scripts provide deterministic discovery, extraction, rendering, and structural validation. They do not call a model API or require a separate API key.

**代理程式負責閱讀和撰寫，指令碼負責處理檔案。** 執行技能的模型會根據素材撰寫結構化的投影片計畫。指令碼依固定規則搜尋檔案、擷取內容、產生簡報並驗證結構，無須另外呼叫模型 API 或提供 API 金鑰。

## Requirements｜系統需求

- Local filesystem access to the selected Windows folder and permission to execute commands.
- Python 3.10+ and Node.js 20+.
- Dependencies from `package-lock.json` and `requirements.txt`.

- 可讀取選定的 Windows 資料夾，並具備執行命令的權限。
- Python 3.10 以上、Node.js 20 以上，以及 `package-lock.json` 和 `requirements.txt` 所列的相依套件。

PowerPoint is not required to generate a PPTX. PowerPoint or another compatible preview tool is needed for visual inspection. Choose an installed font with the glyphs required by the presentation language.

產生 PPTX 無須安裝 PowerPoint。檢查版面時，請用 PowerPoint 或相容的預覽工具開啟簡報，並選用已安裝且涵蓋簡報所需字元的字型。

The helper scripts are portable, but the intended workflow is a user-selected Windows working folder. A remote-only Work session cannot access a `D:\...` path merely because it appears in a prompt.

這些指令碼可跨平台執行，主要使用情境是在 Windows 上選取本機工作資料夾。僅能遠端執行的 Work 工作階段，即使收到 `D:\...` 路徑，也無法直接存取該資料夾。

## Installation｜安裝

Choose your agent below, then expand either a copy-paste installation prompt or manual instructions. The skill lives at the **repository root**; keep its resources and dependency files together.

選擇你使用的代理程式，展開安裝提示詞或手動安裝步驟。技能位於**儲存庫根目錄**，請將資源與相依套件清單放在一起。

Python 3.10+, Node.js 20+, network access for dependency downloads, and local read/write and command execution permissions are required. The manual examples use **Windows PowerShell** and require Git. If the destination already exists, inspect and reuse it rather than running a fresh clone over it; preserve local edits and avoid duplicate installations. Use the Python environment selected by your host or an isolated virtual environment.

安裝需要 Python 3.10 以上、Node.js 20 以上、可下載相依套件的網路連線，以及本機讀寫和執行命令的權限。手動安裝範例使用 Windows PowerShell 和 Git。若目的目錄已存在，請先檢查現有版本，保留本機修改並避免重複安裝。Python 套件可安裝在執行平台指定的環境或獨立的虛擬環境中。

The Windows helper workflow and generated PPTX files have been tested. Claude Code and DeepSeek Harness installation guidance follows their documented skill formats; full live-agent end-to-end runs on those two hosts have not yet been verified. `agents/openai.yaml` is OpenAI-specific metadata; the Python and Node.js helpers do not depend on it.

Windows 上的指令碼流程與產出的 PPTX 已通過測試。Claude Code 和 DeepSeek Harness 的安裝說明依據各自的技能格式撰寫，這兩個平台尚待實際的端對端驗證。`agents/openai.yaml` 是 OpenAI 專用的中繼資料，Python 和 Node.js 指令碼均可獨立於此檔案運作。

### Copy-paste installation prompts｜可直接貼上的安裝提示詞

Paste the selected prompt into the corresponding agent. Installation does not require a presentation source-folder path. A prompt cannot enable local access, persistent skill installation, or permissions that the host does not provide.

將中文或英文提示詞貼入對應的代理程式即可，安裝時無須提供簡報素材路徑。本機存取、永久安裝和執行權限取決於平台設定。

<details>
<summary><strong>ChatGPT / Codex - installation prompt｜安裝提示詞</strong></summary>

```text
Install Folder2Slides from https://github.com/marronyao/folder2slides using the latest main branch.

The skill is at the repository root, not in a nested skills/folder2slides directory. Inspect SKILL.md and preserve scripts/, references/, agents/, package.json, package-lock.json, and requirements.txt together.

Check that this session supports persistent skill installation, local filesystem access, and command execution. In Codex, prefer the built-in skill installer when available; otherwise use a supported user skill directory under the name folder2slides. In ChatGPT Work, use the supported registration/import mechanism; copying files alone may not register the skill. Reuse an up-to-date installation and preserve existing local edits. Do not create duplicates or overwrite unrelated files.

Check for Python 3.10+ and Node.js 20+. In the installed skill directory, run npm ci and install requirements.txt using the host's Python environment or an isolated virtual environment. Verify the pypdf, pptxgenjs, and sharp imports and the required skill resources. If a runtime is missing, report what is needed instead of claiming success.

Confirm the installation location, version, discovery/registration result, and any next-turn or restart requirement. Do not generate a presentation yet. If this chat lacks persistent installation or local execution, explain the limitation and the shortest supported route to a local-capable session. Do not report a temporary download as a completed installation.
```

```text
請從 https://github.com/marronyao/folder2slides 的最新 main 分支安裝 Folder2Slides。技能位於儲存庫根目錄。請檢查 SKILL.md，並保留同層的 scripts/、references/、agents/、package.json、package-lock.json 和 requirements.txt。

先確認此工作階段支援永久安裝技能、本機檔案存取及命令執行。Codex 優先使用內建安裝工具，否則請安裝到支援的使用者技能目錄，名稱為 folder2slides。ChatGPT Work 請使用該版本支援的註冊或匯入方式，並確認註冊成功。沿用最新的既有安裝，保留本機修改，避免重複安裝或覆寫其他檔案。

確認 Python 3.10 以上與 Node.js 20 以上可用。在安裝目錄執行 npm ci，再使用平台的 Python 環境或獨立虛擬環境安裝 requirements.txt 所列套件。驗證 pypdf、pptxgenjs 和 sharp 可載入，並確認技能資源齊全。

請回報安裝路徑、版本、技能辨識或註冊結果，以及是否需要另開對話或重新啟動。先不要產生簡報。若缺少執行環境或權限，請說明缺少的項目，以及切換至支援本機執行環境的最短步驟。暫時下載檔案不算完成安裝。
```

Ordinary ChatGPT web conversations may lack the tools needed for persistent installation and Windows file access.

一般 ChatGPT 網頁對話可能缺少永久安裝技能或存取 Windows 檔案所需的工具。

</details>

<details>
<summary><strong>Claude Code - installation prompt｜安裝提示詞</strong></summary>

```text
Install Folder2Slides in this local Claude Code environment from https://github.com/marronyao/folder2slides using the latest main branch.

Inspect the repository and install the complete repository-root skill as ~/.claude/skills/folder2slides/SKILL.md, with its scripts/, references/, agents/, and dependency files beside it. Do not search for a nested skills directory or require OpenAI-specific metadata to run the helpers. Preserve existing installations and local edits; reuse an up-to-date copy and avoid duplicates.

Check local filesystem and command execution access, Python 3.10+, and Node.js 20+. Run npm ci in the installed skill directory and install requirements.txt with the selected Python environment or an isolated virtual environment. Verify pypdf, pptxgenjs, and sharp imports. Keep dependencies out of presentation source folders.

Confirm that Claude Code discovers folder2slides and report its path, version, and how to invoke /folder2slides. Adapt commands to the actual shell; use Windows paths when running native Windows and mapped paths when using WSL. Do not generate a presentation yet. Report any missing runtime, blocked permission, or unavailable local access accurately, and do not claim a successful installation until the checks pass.
```

```text
請從 https://github.com/marronyao/folder2slides 的最新 main 分支，在本機 Claude Code 環境安裝 Folder2Slides。

檢查儲存庫，將根目錄的完整技能安裝至 ~/.claude/skills/folder2slides/，使 SKILL.md 與 scripts/、references/、agents/ 和相依套件清單位於同一層。無須尋找巢狀 skills 目錄，指令碼也無須 OpenAI 專用中繼資料。請沿用最新的既有安裝並保留本機修改。

確認可存取本機檔案和執行命令，且具備 Python 3.10 以上和 Node.js 20 以上。在安裝目錄執行 npm ci，以選定的 Python 環境或獨立虛擬環境安裝 requirements.txt 所列套件，再驗證 pypdf、pptxgenjs 和 sharp 可載入。相依套件請放在簡報素材資料夾以外。

確認 Claude Code 能辨識 folder2slides，回報安裝路徑、版本及 /folder2slides 的使用方式。依實際 shell 調整命令，原生 Windows 使用 Windows 路徑，WSL 使用掛載路徑。先不要產生簡報。若缺少執行環境、本機存取或權限，請如實回報，通過檢查後才確認安裝完成。
```

</details>

<details>
<summary><strong>DeepSeek Harness - installation prompt｜安裝提示詞</strong></summary>

```text
Install Folder2Slides in this local DeepSeek Harness environment from https://github.com/marronyao/folder2slides using the latest main branch.

Inspect the repository-root SKILL.md and retain all scripts/, references/, agents/, and dependency files. Use the configured DSH_HOME/skills/folder2slides directory, defaulting to ~/.dsh/skills/folder2slides. First check whether a compatible installation already exists in any active skill root, including ~/.agents/skills; reuse it where appropriate and preserve local edits rather than creating duplicate copies.

Check that the skill registry and filesystem skill provider are enabled, that this session has local filesystem and command execution tools, and that Python 3.10+ and Node.js 20+ are available. If the providers are missing, explain the required configuration before changing host settings. Do not treat agents/openai.yaml as a Harness registration requirement.

Run npm ci in the installed skill directory, install requirements.txt with the selected Python environment or an isolated virtual environment, and verify pypdf, pptxgenjs, and sharp imports. Confirm folder2slides appears in the active skill catalog and can be loaded. Adapt commands and file paths to native Windows or WSL as applicable.

Report the installation path, version, discovery result, and how to ask this Harness session to use the skill. Do not assume Codex's dollar-sign invocation syntax applies. Do not generate a presentation yet, and report missing runtimes, permissions, or local access accurately.
```

```text
請從 https://github.com/marronyao/folder2slides 的最新 main 分支，在本機 DeepSeek Harness 環境安裝 Folder2Slides。

檢查根目錄的 SKILL.md，保留 scripts/、references/、agents/ 和相依套件清單。安裝至 DSH_HOME/skills/folder2slides，預設為 ~/.dsh/skills/folder2slides。先檢查所有啟用的技能目錄（包含 ~/.agents/skills）是否已有相容版本，盡量沿用並保留本機修改。

確認已啟用技能登錄服務和檔案系統技能提供者，此工作階段可存取本機檔案和執行命令，且具備 Python 3.10 以上和 Node.js 20 以上。若缺少提供者，先說明需要哪些設定，再修改平台設定。Harness 註冊技能無須 agents/openai.yaml。

在安裝目錄執行 npm ci，以選定的 Python 環境或獨立虛擬環境安裝 requirements.txt 所列套件，並驗證 pypdf、pptxgenjs 和 sharp 可載入。確認目前的技能目錄列出 folder2slides 且可成功載入。請依原生 Windows 或 WSL 調整命令及路徑。

回報安裝路徑、版本、辨識結果，以及如何在此工作階段要求 Harness 使用技能。請依 Harness 的方式呼叫，勿直接套用 Codex 的錢號語法。先不要產生簡報，並如實回報缺少的執行環境、權限或本機存取能力。
```

</details>

### Manual installation｜手動安裝

<details>
<summary><strong>ChatGPT / Codex - manual installation｜手動安裝</strong></summary>

For **Codex**, clone into the user skill directory and install dependencies:

使用 **Codex** 時，請將儲存庫複製到使用者技能目錄，再安裝相依套件。

```powershell
$skillDir = Join-Path $env:USERPROFILE '.agents\skills\folder2slides'
git clone https://github.com/marronyao/folder2slides.git $skillDir
if ($LASTEXITCODE -ne 0) { throw 'Clone failed; inspect any existing installation.' }
Set-Location -LiteralPath $skillDir
npm ci
if ($LASTEXITCODE -ne 0) { throw 'Node dependency installation failed.' }
python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Python dependency installation failed.' }
```

For project-only installation, use `<project>/.agents/skills/folder2slides/`. Refresh or restart the host if the skill does not appear. Invoke it as `$folder2slides` in Codex.

若只供單一專案使用，請安裝至 `<project>/.agents/skills/folder2slides/`。若技能未出現，請重新整理或重新啟動平台。在 Codex 中輸入 `$folder2slides` 即可呼叫。

For **ChatGPT Work**, obtain this repository and use the registration/import mechanism supported by your Work version. Retain the skill resources and install the same dependencies in its local execution environment. A repository ZIP is not guaranteed to be a directly installable package in every Work version. Verify Windows folder access and persistent registration; ordinary ChatGPT web chats may not provide either.

使用 **ChatGPT Work** 時，請取得本儲存庫，並依目前版本支援的方式註冊或匯入技能。保留所有技能資源，在本機執行環境安裝相同的相依套件。各版本對 ZIP 匯入的支援不同，請確認技能已永久註冊，且可存取 Windows 資料夾。一般網頁對話可能缺少這兩項功能。

See [OpenAI's skill documentation](https://learn.chatgpt.com/docs/build-skills) and the [host setup notes](references/setup.md).

另見上方的 OpenAI 技能文件與平台設定說明。

</details>

<details>
<summary><strong>Claude Code - manual installation｜手動安裝</strong></summary>

```powershell
$skillDir = Join-Path $env:USERPROFILE '.claude\skills\folder2slides'
git clone https://github.com/marronyao/folder2slides.git $skillDir
if ($LASTEXITCODE -ne 0) { throw 'Clone failed; inspect any existing installation.' }
Set-Location -LiteralPath $skillDir
npm ci
if ($LASTEXITCODE -ne 0) { throw 'Node dependency installation failed.' }
python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Python dependency installation failed.' }
```

For project-only installation, use `<project>/.claude/skills/folder2slides/`. Confirm that the skill is discovered, then invoke `/folder2slides` with your source-folder request. For WSL or another shell, adapt the installation commands and Windows drive paths to that environment.

若只供單一專案使用，請安裝至 `<project>/.claude/skills/folder2slides/`。確認 Claude Code 已辨識技能後，輸入 `/folder2slides` 並提供素材路徑。使用 WSL 或其他 shell 時，請相應調整命令和磁碟路徑。

See the [Claude Code skill documentation](https://code.claude.com/docs/en/skills).

另見上方的 Claude Code 技能文件。

</details>

<details>
<summary><strong>DeepSeek Harness - manual installation｜手動安裝</strong></summary>

```powershell
$dshRoot = if ($env:DSH_HOME) { $env:DSH_HOME } else { Join-Path $env:USERPROFILE '.dsh' }
$skillDir = Join-Path $dshRoot 'skills\folder2slides'
git clone https://github.com/marronyao/folder2slides.git $skillDir
if ($LASTEXITCODE -ne 0) { throw 'Clone failed; inspect any existing installation.' }
Set-Location -LiteralPath $skillDir
npm ci
if ($LASTEXITCODE -ne 0) { throw 'Node dependency installation failed.' }
python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Python dependency installation failed.' }
```

The Harness skill registry and filesystem provider must be enabled. Default roots also include `<project>/.dsh/skills`, `<project>/.agents/skills`, and the configured user agents directory; reuse an existing installation rather than adding a second copy. Confirm that `folder2slides` appears in the active catalog, then ask Harness to load and use it with your source-folder path. If local execution tools or skill providers are unavailable, resolve the host configuration first.

請啟用 Harness 的技能登錄服務和檔案系統提供者。預設搜尋位置也包括 `<project>/.dsh/skills`、`<project>/.agents/skills` 和已設定的使用者代理程式目錄。優先沿用既有安裝。確認目前的技能清單列出 `folder2slides`，再請 Harness 載入技能並提供素材路徑。若無法在本機執行命令或載入技能，請先完成平台設定。

See the [DeepSeek Harness filesystem skill documentation](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/skill-filesystem/README.md).

另見上方的 DeepSeek Harness 檔案系統技能文件。

</details>

## Prepare a working folder｜準備工作資料夾

```text
D:\Presentations\Research Update\
|-- requirements.txt
|-- 1\
|   |-- requirements.txt
|   `-- background.md
|-- Slide_2\
|   |-- instructions.txt
|   |-- report.pdf
|   `-- results.png
|-- Chapter-10 Discussion\
|   |-- notes.markdown
|   |-- workflow.svg
|   `-- imaging.tiff
`-- presentation.pptx             Generated output
```

Only immediate numbered subfolders define chapters. Supported files within a chapter are discovered recursively. Named prefixes are case-insensitive: `slide`, `slides`, `chapter`, `section`, and `module`. A descriptive suffix can follow a space, underscore, or hyphen.

僅工作資料夾下一層的編號資料夾會被視為章節。程式會遞迴搜尋各章內支援的檔案。`slide`、`slides`、`chapter`、`section` 和 `module` 等前綴不區分大小寫，編號後可用空格、底線或連字號接上章節名稱。

Names `1` and `Slide_01` are rejected as duplicate chapter numbers. Arbitrary names such as `experiment_2` are not chapters. Symlinks and Windows junctions are skipped.

`1` 和 `Slide_01` 的章節編號相同，同時出現會報錯。`experiment_2` 等自訂名稱不會被視為章節。程式會略過符號連結和 Windows 目錄接合點。

### Optional instructions｜選用的製作指示

Example root `requirements.txt`:

工作資料夾根目錄的 `requirements.txt` 範例

```text
Audience: research master's students.
Language: English.
Duration: 15 minutes.
Target: approximately 12 slides including the cover.
Style: white background, dark text, green accent.
Use only the supplied evidence.
Include sources in speaker notes.
```

```text
對象：研究型碩士生。
簡報語言：英文。
時長：15 分鐘。
頁數：含封面約 12 張。
風格：白底、深色文字，以綠色點綴。
僅使用所附素材作為依據。
請在演講者備忘稿中註明來源。
```

Example chapter `requirements.txt`:

章節資料夾的 `requirements.txt` 範例

```text
Chapter title: Experimental results
Allocate 3 slides.
Use results.png without cropping its labels.
Explain the experimental comparison before discussing the result.
Keep methodological details in speaker notes.
```

```text
章節名稱：實驗結果
使用 3 張投影片。
使用 results.png，保留完整標籤。
先說明實驗比較了哪些條件，再討論結果。
方法細節放在演講者備忘稿中。
```

Recognized instruction filenames use the stems `requirements`, `instructions`, `brief`, or `readme`, with `.txt`, `.md`, or `.markdown` extensions. If none are present and a scope contains exactly one immediate TXT file, that file becomes its optional instructions. Multiple other TXT files remain materials. A user-designated instruction file takes precedence over filename discovery.

指示檔可命名為 `requirements`、`instructions`、`brief` 或 `readme`，副檔名可用 `.txt`、`.md` 或 `.markdown`。若該層沒有符合名稱的檔案，且僅有一個直屬的 TXT 檔，程式會將其作為指示檔。若有多個其他 TXT 檔，則均作為素材。使用者明確指定的指示檔優先。

All skill resources are in English. Presentation content follows the language requested by the user or project instructions.

技能的執行資源使用英文。簡報內容的語言依使用者或專案指示決定。

## Generate a presentation｜產生簡報

Ask the agent to use the skill with an absolute input path. The example uses Codex syntax; in Claude Code use `/folder2slides`, in ChatGPT select the installed skill when available, and in DeepSeek Harness ask it to load `folder2slides` through its skill mechanism:

提供素材資料夾的絕對路徑。下例使用 Codex 語法。Claude Code 使用 `/folder2slides`，ChatGPT 可選取已安裝的技能，DeepSeek Harness 則可透過其技能機制載入 `folder2slides`。

```text
Use $folder2slides with D:\Presentations\Research Update.
Follow the overall and chapter instructions.
Save an editable PPTX directly in that folder.
```

```text
請用 $folder2slides 處理 D:\Presentations\Research Update。
遵循整份簡報及各章節的製作指示。
請將可編輯的 PPTX 直接存入該資料夾。
```

The agent scans the folders, reads the sources, authors a slide plan in chapter order, generates `presentation.pptx`, and checks the result. Intermediate files stay in `<working-folder>/.folder2slides/`. Use a fresh output filename for revisions.

代理程式會掃描資料夾、閱讀素材、依章節順序規劃投影片，再產生並檢查 `presentation.pptx`。中間檔案存於 `<working-folder>/.folder2slides/`。產生修訂版時請使用新檔名。

Within each chapter, the agent organizes sources around the audience's questions rather than filename order. A question, method, main result, supporting check, and limitation can become separate slides even when they share one folder. Related text and images can be combined; redundant or irrelevant files need not appear on slides. New plans include a `sourceMap` that accounts for every material and identifies the slides that use it, or records why it is reference-only or excluded. The renderer verifies this accounting and chapter assignments, but the agent still reviews narrative coherence and factual accuracy. Older plans without a map still render with an explicit coverage warning.

每章依聽眾關心的問題編排內容。即使素材放在同一資料夾，研究問題、方法、主要結果、驗證和限制也可各用一張投影片說明。相關圖文可放在一起，重複或無關的素材可以略過。新計畫的 `sourceMap` 會逐一記錄素材用在哪些投影片，或說明僅供參考及排除的原因。產生簡報時，程式會核對素材用途與章節歸屬，代理程式仍須檢查敘事是否連貫、內容是否正確。舊計畫若缺少 `sourceMap`，仍可產生簡報，但會顯示素材涵蓋情況的警告。

### Run the helpers manually｜手動執行指令碼

Run these commands from the installed skill directory:

請在已安裝技能的目錄中執行下列命令。

```powershell
$projectRoot = 'D:\Presentations\Research Update'
python .\scripts\scan_folder.py --root $projectRoot
```

The scanner creates `.folder2slides/manifest.json` and extracted reading copies. The agent must then create `.folder2slides/plan.json` using the [plan format](references/plan-format.md). Scanning alone does not create a meaningful slide plan.

掃描程式會建立 `.folder2slides/manifest.json` 並擷取內容供閱讀。接著，代理程式須依上方連結的計畫格式撰寫 `.folder2slides/plan.json`。掃描僅完成素材整理，投影片內容仍需另行規劃。

```powershell
node .\scripts\render_deck.mjs `
  --root $projectRoot `
  --plan (Join-Path $projectRoot '.folder2slides\plan.json') `
  --output-name 'Research Update.pptx'

python .\scripts\validate_pptx.py `
  --file (Join-Path $projectRoot 'Research Update.pptx')
```

## Supported formats and editability｜支援格式與可編輯範圍

| Input | Processing | Result in PowerPoint |
| --- | --- | --- |
| TXT, MD, MARKDOWN | Reading copies for agent synthesis | Authored text is editable |
| PDF | Page-labelled text extraction with `pypdf` | Authored summaries are editable; source page layouts are not imported |
| PNG, JPG, JPEG | Orientation handling and compatibility conversion | Movable, resizable image objects |
| SVG | Raster conversion with `sharp` | Image object; vector paths are not separately editable |
| TIF, TIFF | Raster conversion; selectable frames | Image objects; frame 0 is the default |

| 輸入格式 | 處理方式 | 在 PowerPoint 中的結果 |
| --- | --- | --- |
| TXT、MD、MARKDOWN | 建立文字副本，供代理程式閱讀與整合 | 撰寫的文字可編輯 |
| PDF | 以 `pypdf` 擷取文字並標示頁碼 | 摘要可編輯，不匯入來源頁面的版面 |
| PNG、JPG、JPEG | 處理圖片方向並轉換為相容格式 | 圖片可移動及縮放 |
| SVG | 以 `sharp` 轉成點陣圖 | 可編輯整個圖片物件，無法逐條編輯向量路徑 |
| TIF、TIFF | 轉成點陣圖，可指定影格 | 以圖片物件呈現，預設使用第 0 個影格 |

SVG is a vector input format; TIFF is a raster input format. Active SVG content and external references are rejected. Original source assets are retained.

SVG 是向量格式，TIFF 是點陣格式。程式會拒絕含主動式內容或外部參照的 SVG，並保留原始素材。

## Current limits｜目前限制

- No bundled OCR for scanned or image-only PDFs. Empty extracted pages are flagged for inspection or OCR.
- No automatic reconstruction of charts, image labels, or SVG paths as editable objects.
- No arbitrary PPTX template import or nested chapter hierarchy.
- The renderer provides a fixed 16:9 canvas and five layouts: cover, section, bullets, image, and split.
- Density checks cannot guarantee visual fit. Inspect the exported slides, particularly for CJK text and unavailable fonts.
- Structural validation checks package integrity, XML, slide count, native text, and internal relationships. It does not verify claims or certify visual quality.
- Local file processing does not imply an offline model: material read by the host agent follows that host's normal processing behavior.

- 掃描版或純影像 PDF 需要另外執行 OCR。程式會標示未擷取到文字的頁面，供人工檢查或辨識。
- 圖表、圖片標籤和 SVG 路徑無法自動重建為獨立可編輯的物件。
- 不支援匯入任意 PPTX 範本或建立多層章節。
- 簡報固定為 16:9，提供封面、章節頁、條列、圖片和圖文分欄五種版面。
- 內容密度檢查無法保證文字一定放得下。匯出後請檢查版面，尤其是中日韓文字和缺少字型的情形。
- 結構驗證會檢查檔案完整性、XML、投影片數量、原生文字和內部關聯。論述是否正確、版面是否合宜，仍須另外審閱。
- 檔案在本機處理，模型是否連線及其如何處理讀取的素材，取決於執行技能的平台。

## Development and tests｜開發與測試

```powershell
npm ci
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Tests cover chapter naming and order, duplicate detection, instruction selection, nested discovery, PDF extraction, real PPTX output, editable text and notes, PNG/JPEG/SVG/TIFF handling, chapter-order and density errors, path containment, source preservation, and overwrite prevention. Multi-file tests cover 24 materials distributed over multiple slides, shared source assignments across slides, omission detection, source-to-chapter assignments, unused-material reasons, and automatic source notes. Install both Node and development Python dependencies to run the full integration tests.

測試涵蓋章節命名與排序、重複編號、指示檔選取、子目錄搜尋、PDF 文字擷取、實際 PPTX 輸出、文字與備忘稿的可編輯性、各種支援的圖片格式、章節順序與內容密度錯誤、路徑範圍、原始檔案保留及防止覆寫。多檔案測試使用 24 份素材，檢查跨頁分配、同一素材用於多頁、素材遺漏、章節歸屬、未採用的原因，以及自動加入的來源備註。完整整合測試需要 Node.js 相依套件和 Python 開發用套件。

## Repository contents｜儲存庫內容

| Path | Purpose |
| --- | --- |
| `SKILL.md` | Agent instructions and workflow |
| `agents/openai.yaml` | Skill display metadata |
| `scripts/scan_folder.py` | Chapter discovery and text extraction |
| `scripts/render_deck.mjs` | Editable PPTX rendering |
| `scripts/validate_pptx.py` | Saved PPTX structural checks |
| `references/` | Host setup and slide-plan specification |
| `tests/` | Behavioral and integration tests |

| 路徑 | 用途 |
| --- | --- |
| `SKILL.md` | 代理程式的操作指示與工作流程 |
| `agents/openai.yaml` | 技能顯示資訊 |
| `scripts/scan_folder.py` | 辨識章節並擷取文字 |
| `scripts/render_deck.mjs` | 產生可編輯的 PPTX |
| `scripts/validate_pptx.py` | 檢查已儲存的 PPTX 結構 |
| `references/` | 平台設定與投影片計畫格式 |
| `tests/` | 行為測試與整合測試 |

Runtime dependencies, generated presentations, test caches, and local demonstration output are excluded from version control.

版本控制不收錄執行時相依套件、產生的簡報、測試快取或本機示範輸出。

## License｜授權條款

[MIT](LICENSE). Third-party dependencies retain their respective licenses.

本專案採用 MIT 授權。第三方相依套件各自適用原有授權條款。
