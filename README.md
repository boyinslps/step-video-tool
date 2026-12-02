# 步驟影片工具 step-video-tool

把截圖，或老師自己錄的影片，做成「**游標動畫＋紅圈／框＋按鍵提示＋下方字卡**」的步驟教學 MP4，嵌進學習單給學生看。

made by 資訊老師黃博胤

## 先看影片

### 1. 怎麼使用這個工具（65 秒）

![如何使用步驟影片工具（預覽動畫）](demo/教學_如何使用步驟影片工具_預覽.gif)

為什麼要請 Agent（AI 助手）操作 → 開 Agent → 用說的交代要做什麼影片 → Agent 截圖、寫 spec → 跑 `render.ps1`／`overlay.ps1` 轉 mp4 → 看成品、請 Agent 修改 → 放進學習單 → 4 個注意事項。
上面是縮小的預覽動畫；[點這裡看 mp4 原檔](demo/教學_如何使用步驟影片工具.mp4)。

### 2. 用這套工具做的成品：電腦的 DNS 在哪裡（63 秒）

![DNS 示範影片（預覽動畫）](demo/示範_電腦的DNS在哪裡_預覽.gif)

教「電腦的 DNS 在哪裡、怎麼改成 1.1.1.1」。開頭藍色說明卡只停 1 秒，每一步一張字卡（步驟編號＋一句話＋小提示），畫面上用紅圈框出要按的地方。[mp4 原檔](demo/示範_電腦的DNS在哪裡.mp4)

### 3. 學生學習單裡的步驟影片（69 支，約 23 MB）

按課程分資料夾放在 [`範例影片/`](範例影片/)（四上、五上、特教、技能闖關、競賽）。點進 mp4 檔，GitHub 會直接播放。

「如何使用」那支不是用工具本身轉的（工具要在 Windows 跑），是用 [`demo/build_tutorial_video.py`](demo/build_tutorial_video.py)（Pillow＋ffmpeg）畫的，版型照工具的成品；要改內容，改這個檔再重跑：`python demo/build_tutorial_video.py 輸出.mp4`。

## 怎麼用（一定要請 Agent）

這個工具是一堆 PowerShell／C# 腳本和 JSON 規格檔，自己手寫 spec 又長又容易錯，**用法就是：在專案資料夾開 Agent（例如 Claude Code），用說的交代它做什麼影片。**

1. 在這個 repo 的根目錄開 Agent，叫它先讀 `工作台/步驟影片工具/README.md` 和 **`工作台/步驟影片工具/步驟影片製作規範.md`**。
2. 說清楚三件事：教什麼、幾步、給誰看。例：「做一支給五年級學生看的影片，教他們在 Google 文件把標題設成『標題 1』，共 3 步；用 cdp.ps1 截圖、寫好 spec、轉成 mp4；開頭藍卡只停 1 秒。」
3. Agent 會截圖、寫 `specs/*.json`，再執行 `render.ps1`（截圖＋spec → mp4）。有自己錄的影片，就改用 `overlay.ps1`（把字卡、紅圈、箭頭疊上去、剪掉多餘片段）；範本提示詞見 `工作台/步驟影片工具/L10_操作影片加工提示詞.md`。
4. 看成品，照規範最後的「驗收清單」檢查；不滿意直接講（「字卡太長」「紅圈再大一點」），讓 Agent 改 spec 再轉一次。
5. 把 mp4 放進課程的 `assets/`，學習單用 `<video controls playsinline preload="none">` 嵌進去。

## 這個 repo 是什麼

從備課平台（lesson-prep）專案的 `工作台/步驟影片工具` 整個複製出來，**內容原封不動**：

| 檔案 | 做什麼 |
|---|---|
| `StepVideo.cs` | 畫逐格 PNG 的核心：游標動畫、紅圈、框、按鍵提示、字卡、藍色標題卡 |
| `render.ps1` | 讀 `specs/*.json`，畫逐格 PNG，再用 ffmpeg 合成 H.264 MP4 |
| `overlay.ps1` | 把字卡／紅圈／箭頭疊到**老師自己錄的影片**上（可剪掉多餘片段） |
| `cdp.ps1`、`cap_*.ps1` | 用 Chrome DevTools 協定開另一個 Chrome，截 1280×720 原尺寸圖、點按鈕、選字 |
| `mock*.html`、`keyboard.html`、`v1_msg.html` | 示意畫面（不用登入真的網站就能截圖） |
| `build_*.py`、`make_keyboard.py`、`export_l08_steps.py` | 各課步驟影片的 spec 產生程式 |
| `specs/*.json` | 已做過的 85 支影片規格，可當範例 |
| `步驟影片製作規範.md` | **做影片要照著做的規則**：規格、字卡寫法、畫面標記、隱私檢查、命名、嵌進學習單、驗收清單 |
| `L10_操作影片加工提示詞.md` | 交給本機 AI 去加工錄影的提示詞範本 |
| `README.md`（在 `工作台/步驟影片工具/` 裡） | 原本的詳細使用說明 |

## 資料夾結構（刻意保留原樣）

```
工作台/步驟影片工具/   ← 所有程式、spec、示意畫面
demo/                  ← 示範影片
```

**請保持 `工作台/步驟影片工具/` 這個路徑**：`overlay.ps1` 會用「這個資料夾往上兩層」當專案根目錄，spec 裡的 `source`（老師自己錄的影片）是寫「相對專案根目錄」的路徑，所以 repo 根目錄就是專案根目錄；錄影放在 repo 內任何資料夾，`source` 寫成相對 repo 根目錄的路徑即可。

## 使用前要知道

- **只能在 Windows 跑**：PowerShell、.NET（`System.Drawing`）、Chrome。
- **ffmpeg 路徑寫死**在 `render.ps1`、`overlay.ps1`：`C:\Users\Roki\tools\ffmpeg\bin\ffmpeg.exe`，換電腦要改成你自己的路徑。
- **畫面不要有真的學生姓名、帳號、頭像**：做完先自己看過再公開。`範例影片/` 裡有幾支是疊在老師真實螢幕錄影上的（例如繳交教學），畫面看得到老師的瀏覽器分頁和 Classroom，已經公開在學生網站上，但換成別的用途前請再確認。
- **截圖沒有放進這個 repo**（原專案有 140 張 PNG）。`specs/*.json` 裡寫的 `shots/…png` 因此不存在，舊 spec 不能直接重新轉檔；用 `cap_*.ps1` 重新截圖，或自己放一張圖到 `工作台/步驟影片工具/shots/` 再改 spec。`shots/` 裡留下的只有各張圖對應的座標檔（`*_rects.json`）。
- 部分 spec 的 `source`、說明文字是備課平台專案（五上、四上課程）的路徑與內容，當範例看就好。
- 轉出的 `.mp4`、逐格暫存 `frames_*/`、Chrome 暫存設定檔 `chprof*/` 都被 `.gitignore` 排除。
- 還沒編譯驗證過的地方：標題卡最長 1 秒的上限（`StepVideo.cs` 的 `titleMax`），第一次在 Windows 轉檔時請確認沒有編譯錯誤。
