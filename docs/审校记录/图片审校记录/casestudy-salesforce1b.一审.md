# casestudy-salesforce1b.jpg 一审日志

我逐区域对照了原图和渲染图。没有残留英文：保留的 salesforce logo、+151%、99%，以及公司、产品、人名都符合规则。19 个 block 的 en 与原图一致；初译补入的 OCR 漏行核对无误。数字（2023、151%、18倍、231/13天、2倍、810万小时、99%、60%、83,000、79%、33个、5%、2025年10月、2026年8月、37项、1%）都已核对，无误。术语与术语表一致：agent→智能体，pull request→拉取请求（pull request），surface→界面，as-converted→按转换后基准，beneficially own→实益拥有。跨栏句的处理方式合理，予以保留。重新渲染 19 块，无溢出、无缩小。

- Customer since 2023｜胶囊标签内文字左对齐，整体偏左约 8px；其他案例图该标签均居中｜align 由 left 改为 center｜非实质性（版式）
- Quarter over quarter productivity gains…｜“估计按/年化计算”在词中断行，读来生硬｜改为“环比生产力提升（年化估计\n为810万小时）”｜非实质性（表达+版式）
- Impact（标题）｜中文较短，“背景”段末到“成效”标题的留白约 125px，远大于原图的约 53px｜bbox 上沿由 1500 上移到 1430，恢复原段距｜非实质性（版式）
- Salesforce made Claude Code the primary…｜随标题一起上移（上沿由 1536 改为 1466，下沿不变，仍能遮住原文）；“default coding model”译作“默认编码模型”，与术语表及其他案例图的 coding→编程 不一致，改为“默认编程模型”；“231人天”可能被拆在两行，在“人”“天”之间加不换行连接符｜非实质性（版式+术语统一）
- Beyond engineering, Claude powers Slackbot…｜上一段上移后段距过大｜bbox 上沿由 1960 上移到 1816，恢复原段距｜非实质性（版式）
- In October 2025, Salesforce named…｜品牌名“Headless 360”被拆在两行（“Headless / 360开放了”），而且末行只有“作。”一个字（孤字成行）｜“Headless 360”和“Agentforce 360”改用不换行空格；精简措辞消除孤字：“信任边界之内”改为“信任边界内”，“保留在由Salesforce管理”改为“保留在Salesforce管理”，“对完整的收入周期”改为“对完整收入周期”，删去“让销售人员和智能体能够”中的“能够”｜非实质性（版式）

共修改 6 处，实质性 0 处。
