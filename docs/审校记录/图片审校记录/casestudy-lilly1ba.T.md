# casestudy-lilly1ba.jpg 图片初译日志

- 文本块：16 个（右上角标签、标题、3 个小标题、3 组指标（“5x”译“5倍”）、引语及署名、正文 5 段）。
- 保留英文：Lilly logo（不译不遮罩）；“50,000+”“>85%”（纯数字，不遮罩）；正文中 Lilly、Eli Lilly and Company、Anthropic、Claude、Claude Enterprise、Claude Science、Amazon Bedrock；人名 Diogo Rau。署名职务译“Eli Lilly and Company执行副总裁兼首席信息与数字官”。
- 术语/措辞：rollout → 部署；enterprise readiness roadmap → 企业就绪路线图；data loss prevention hooks → 数据防泄漏钩子（hooks）；skills and plugins → 技能和插件；Results/Background/Impact → 成果/背景/成效（与 Bristol 案例一致）。
- 难点：右上角黑色胶囊标签手工指定遮罩色 #141412、白字；标题原为两行，用 \n 保持两行并扩大 bbox 避免自动缩小；第三个指标说明按原图强制分两行。引语框为灰底，auto 取色正常。中文较紧凑，段落下方留白较多，属正常。
- 复查两轮：无英文残留、无遮挡分隔线/灰框/logo、无缩小、无溢出。
