/* _stimuli_questionnaire.js — 示例页「交互页换屏」的数据（虚构问卷）。
 * 形状照 references/interactive_components.md §4.2：faithful.html 读 trials[].stimulus + measures[]。
 * （interactive_template/_stimuli.example.js 是 faithful_choice.html 的形状，faithful.html 读不了它。）
 * 每一屏都设 requireAnswer: false：示例页只为看换屏，不必作答也能往下翻；真实问卷按原程序的必答规则写。 */
window.DECK_STIMULI = {
  meta: { deck: "motion-gallery", lang: "zh", mode: "faithful", syncId: "gallery-questionnaire", channel: "motion-gallery-sync" },
  trials: [
    {
      id: "w1",
      source: "示例问卷（虚构）",
      framingHtml: "这是一项关于<b>日常作息</b>的追踪调查。每三个月请你回答一次，每次约 5 分钟。",
      stimulus: {
        kind: "text",
        source: "知情同意",
        text: "本调查询问你最近一个月的睡眠，以及上床之后使用手机的情况。\n\n" +
              "你的回答只用于研究，不会与你的姓名放在一起。你可以随时停止作答，停止不会带来任何不利后果。\n\n" +
              "点击「下一步」，表示你已阅读以上内容并同意参加。"
      }
    }
  ],
  measures: [
    { kind: "likert", label: "睡眠", title: "最近一个月的睡眠", points: 4, anchorLo: "从不", anchorHi: "几乎每晚", requireAnswer: false,
      items: [ { stem: "躺下后 30 分钟仍然睡不着" }, { stem: "夜里醒来后难以再次入睡" } ] },
    { kind: "likert", label: "手机使用", title: "上床之后的手机使用", points: 6, anchorLo: "从不", anchorHi: "每晚", requireAnswer: false,
      items: [ { stem: "上床后刷短视频" }, { stem: "上床后看聊天消息" } ] },
    { kind: "forced-choice", label: "生活事件", title: "过去三个月里，你是否经历过下面的事？", requireAnswer: false,
      options: [ { key: "move", label: "搬家" }, { key: "job", label: "换工作或开始上学" }, { key: "none", label: "都没有" } ] }
  ]
};
