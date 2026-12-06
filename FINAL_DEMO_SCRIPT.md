# Discovery Atlas Final Demo Recording Script

Live website: https://discovery-atlas-dso576-final.streamlit.app/

Target: about 7 to 8 minutes, within the final 5–8 minute requirement.

English paragraphs are spoken. Chinese actions and notes are recording instructions, not narration.

## Recording order

| Clip | Speaker | Original role | Approximate time |
| --- | --- | --- | --- |
| 1 | Benazira Mussaibekova | User and decision | 0:00 - 0:45 |
| 2 | Jennifer Zhong | Main features | 0:45 - 2:00 |
| 3 | Jui Tzu Hsu Nita | Interpretation | 2:00 - 3:35 |
| 4 | Lewis Li | Interactions and Difficult case | 3:35 - 6:20 |
| 5 | Andy Chen | Limitation and next step | 6:20 - 7:30 |

## Before recording

- 每位组员独立录制时，先设置好本节起始状态。不要假设另一位组员的筛选状态会自动同步到自己的浏览器。
- 录制前打开新无痕窗口并唤醒网站。等待 Querying listening evidence 完成再解释结果；保留操作与真实结果，纯等待可缩短，给整体时长留余量。
- 固定数据覆盖 2005-02-13 至 2026-12-03 UTC。Last 30 observed days 对应 2026-11-04 至 2026-12-03，与录制当天日期无关。
- 初始条件为 All listeners、Min listens 1、Min listeners 5、Min avg active days 1、MBID status Any；最大听众限制关闭，Exclude artists 为空。

## 1 Benazira Mussaibekova — User and decision

0:00 - 0:45

**起始状态：** 打开新无痕窗口，进入 Shortlist。使用完整日期范围、All listeners，以及默认 shortlist 条件。画面停在标题、数据说明和指标卡片。

**操作 1：** 介绍使用者和决策，再指向顶部的真实事件数与听众数。

I am a playlist editor deciding which artists deserve a closer look for a discovery playlist. Discovery Atlas helps me investigate repeat engagement across listeners, active days, and tracks. It supports editorial judgment rather than predicting commercial success.

Our earlier feedback identified two problems: only five listeners and unreliable inputs. This revision uses one million real listening events from 15,819 listeners, with clearer date controls and recovery messages. We will show how those changes support an actual shortlisting decision.

**交接状态：** 保留完整数据范围和所有默认条件，交给 Jennifer。

## 2 Jennifer Zhong — Main features

0:45 - 2:00

**起始状态：** 完整日期 2005-02-13 至 2026-12-03；All listeners 已勾选；Min listens 1、Min listeners 5、Min avg active days 1、MBID status Any；最大听众限制关闭，Exclude artists 为空。

**操作 1：** 依次指向三个页面入口，展开 Shortlist filters，把 Min avg active days 从 1 改成 2，按 Enter。等待结果显示 4,481。

The app connects three views: Shortlist, Artist detail, and Listeners. Dates and listener selections apply across them. Shortlist filters narrow the candidate list and artist picker, while the headline cards continue to describe the broader date and listener selection.

I keep the minimum audience at five sampled listeners and raise average active days from one to two. The shortlist falls from 6,920 to 4,481 artists. This requires more sustained listening evidence, although five listeners is still a small audience for an individual artist.

**操作 2：** 点击 Download shortlist CSV。随后选择 Artist detail，在 Artist 输入框搜索 Mission of Burma，再点击匹配选项。

I can export every matching artist, including stable IDs and numeric metrics, using Download shortlist CSV. Then I open Mission of Burma in Artist detail to check the evidence behind its ranking before making a decision.

**交接状态：** 停在 Mission of Burma 的 Artist detail；Min avg active days 保持 2，交给 Nita。

## 3 Jui Tzu Hsu Nita — Interpretation

2:00 - 3:35

**起始状态：** 完整日期和所有听众；Min listeners 5、Min avg active days 2；Artist detail 中选择 Mission of Burma。若独立录制，先设置好再开始口播。

**操作 1：** 指向 Mission of Burma 的六张指标卡片，重点展示 55、5、100.0%、9.40 和 -0.27。

Mission of Burma has 55 countable listens from five sampled listeners. Its 100 percent return rate means all five were observed on at least two different UTC days. It does not describe the artist's entire audience. Average active days is 9.4 days per listener in this selection.

Return momentum is approximately minus 0.27. This is a difference in late-window return-play share relative to the listeners' activity baseline. It is not a 27 percent decline in market popularity.

**操作 2：** 向下展示两种月度图、30-day return and depth、听众明细和曲目表。最后切回 Shortlist 指向 Pair return rate 35.5%。

The upper monthly chart counts M4 plays after the suspected double-scrobble rule. The lower M5 figures use each event's own MusicBrainz artist credits and all logged plays. M5's 30-day return can include a later play on the same day; M4 requires different days. Here, M5 covers one listener with a reported artist MBID, compared with five in M4. Its zero percent 30-day return is a different result on a smaller matched subset.

Back in the overview, the 35.5 percent pair return rate weights listener-artist pairs, not the global music audience. I would investigate this artist further, while checking which listeners and tracks drive its result.

**交接状态：** 切回 Shortlist，保留完整日期及 Min avg active days 2，交给 Lewis。

## 4 Lewis Li — Interactions and Difficult case

3:35 - 6:20

**起始状态：** 完整日期、All listeners；Shortlist 页面；Min listeners 5、Min avg active days 2。窗口要能同时看到日期控件和指标，必要时滚动。

**操作 1：** 展开 End date 的日历，点击 2026 年 12 月 2 日。等待 Applied selection 更新，并确认 Listeners 为 1,233、Countable listens 为 945,734 后再念结果。

I will test the calendar issue from our feedback. I change the end date to December second, 2026. The selected end day is included in UTC. After the query finishes, countable listens fall from about 998 thousand to about 946 thousand, and observed listeners fall to 1,233. These results reflect the requested dates rather than keeping the old totals.

**操作 2：** 点击 Last 30 observed days，等待起止日期变为 2026-11-04 和 2026-12-03。确认 Countable listens 为 64,933，Listeners 为 15,791。

Next, Last 30 observed days selects November fourth through December third. This shortcut uses the frozen dataset's last observed date, not today's date. The cards and supporting views update together. The shortlist still applies our separate minimum-audience and active-day criteria.

**操作 3：** 点击 Start date 中的年份 2026，按一次键盘向上箭头改成 2027，再点击页面标题离开输入框。展示错误提示，然后点击 Reset dates and listeners。

For an invalid input, I move the start year to 2027 while the end remains in 2026. The app explains that the start must be on or before the end. It does not silently swap my dates. Reset dates and listeners restores the full range and all listeners.

**操作 4：** 取消勾选 All listeners，保持 Listeners 为空。展示 No listens in this period，切换三个页面确认旧表格和图表消失。再点击 Reset dates and listeners，等待 15,819 与 998,136 恢复。

Now I clear the listener selection. Each view explains that there are no listens in this period and how to recover. Old artist results are cleared, and an empty selection does not secretly mean everyone. I reset again and the full-data results return. These checks demonstrate both input validation and a recoverable difficult case.

**交接状态：** 完整日期和所有听众已恢复。Shortlist 条件仍为 Min listeners 5、Min avg active days 2；重置按钮不负责恢复 shortlist 条件。交给 Andy。

## 5 Andy Chen — Limitation and next step

6:20 - 7:30

**起始状态：** 保持完整日期和所有听众，展开 Data coverage and source。指向抽样说明、Volume concentration 和 MBID coverage。

**操作 1：** 先解释当前限制，再收束到可做的用户决策；最后停在 Shortlist 或数据来源说明。

The larger dataset still has an important limitation. It is sampled from one daily submission dump, including imported histories, rather than a consistent population panel. One listener contributes about 26 percent of events. Missing plays can understate returns, and only about 2.1 percent of events include submitted artist MBIDs.

We used a documented PORTS audit skill to check date boundaries and recovery. We also replaced a biased first-million slice with fixed-seed sampling across the complete dump.

My next step is to listen to shortlisted artists and seek broader evidence. A future version should use a more consistently observed panel. This app supports investigation, not proof of popularity or commercial emergence.

**交接状态：** 结束录制，不添加尚未完成的功能或未来承诺。

## Before sharing

- 每位组员只念自己的英文口播；片段顺序为 Benazira、Jennifer、Nita、Lewis、Andy。
- 保留筛选前后画面，确保查询完成后的数字与本节起始设置一致。若不一致，先检查日期、All listeners 和 shortlist 条件。
- 声音清楚且音量接近；视频总长 5 至 8 分钟；链接需能直接观看。
- 上传后用未登录窗口测试视频链接，再把真实链接更新到 README 和最终 response letter。当前脚本不代表视频已录制或提交。

Verified recording selections and remaining data limitations are recorded in [the December 6 review](docs/review-2026-12-06.md).
