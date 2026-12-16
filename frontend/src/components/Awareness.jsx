import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import guide from '../locales/awareness.json'
import activities from '../locales/awarenessActivities.json'
import learning from '../locales/awarenessLearning.json'
import './Awareness.css'

const labels = {
  en: ['Cybersecurity Awareness', 'Search cybersecurity topics…', 'No matching topics. Try scam, password or account.', 'Open topic', 'Back to all topics', 'Download Awareness Guide', 'Sources', 'Cybersecurity Knowledge Quiz', 'Practice with situations from the guide.', 'Checklist complete.', 'Correct', 'Review this answer', 'Next question', 'See score', 'Final score', 'Retake Quiz', 'Reading language', 'I reviewed these safety checks:', 'What you will learn', 'What it means', 'Fictional example', 'Warning signs', 'What to do', 'Key takeaway', 'Four everyday safety habits', 'Choose a scam to learn about', 'Key ideas', 'ViberGuard Learning Center'],
  mm: ['ဆိုက်ဘာလုံခြုံရေး အသိပညာ', 'ဆိုက်ဘာလုံခြုံရေး အကြောင်းအရာ ရှာပါ…', 'ကိုက်ညီသော အကြောင်းအရာ မတွေ့ပါ။ လိမ်လည်မှု၊ စကားဝှက် သို့မဟုတ် အကောင့်ဖြင့် ရှာကြည့်ပါ။', 'အကြောင်းအရာကို ဖတ်ရန်', 'အကြောင်းအရာအားလုံးသို့ ပြန်သွားရန်', 'အသိပညာလမ်းညွှန် ဒေါင်းလုဒ်လုပ်ရန်', 'ကိုးကားရင်းမြစ်များ', 'ဆိုက်ဘာလုံခြုံရေး ဉာဏ်စမ်း', 'လမ်းညွှန်ပါ အခြေအနေများဖြင့် လေ့ကျင့်ပါ။', 'စစ်ဆေးမှု ပြီးပါပြီ။', 'မှန်ပါတယ်', 'အဖြေကို ပြန်လေ့လာပါ', 'နောက်မေးခွန်း', 'ရမှတ်ကြည့်ရန်', 'စုစုပေါင်း ရမှတ်', 'ပြန်ဖြေရန်', 'ဖတ်ရှုမည့် ဘာသာစကား', 'ဤလုံခြုံရေးအချက်များကို စစ်ဆေးပြီးပါပြီ။', 'သင်လေ့လာရမည့်အချက်', 'အဓိပ္ပာယ်', 'စိတ်ကူးယဉ်ဥပမာ', 'သတိပြုရန် လက္ခဏာများ', 'လုပ်ဆောင်ရန်', 'အဓိက မှတ်သားရန်', 'နေ့စဉ် လုံခြုံရေးအလေ့အကျင့် လေးခု', 'လိမ်လည်မှုပုံစံကို ရွေးချယ်လေ့လာပါ', 'အဓိက အချက်များ', 'ViberGuard သင်ယူရေးစင်တာ'],
}
const quizTopic = { id: 'quiz', title: { en: labels.en[7], mm: labels.mm[7] }, description: { en: labels.en[8], mm: labels.mm[8] } }
const topics = [...guide.topics, quizTopic]
const symbols = ['shield', 'alert', 'link', 'lock', 'shield', 'lock', 'alert', 'shield', 'shield', 'check', 'check']
const paths = {
  shield: 'M12 22C6 20 4 15 4 10V5l8-3 8 3v5c0 5-2 10-8 12Z',
  alert: 'M12 3 2 21h20L12 3Zm0 6v5m0 3v1',
  link: 'm10 13 4-4m-6 8-2 2a4 4 0 0 1-6-6l5-5a4 4 0 0 1 6 0m2 8a4 4 0 0 0 6 0l5-5a4 4 0 0 0-6-6l-2 2',
  lock: 'M5 11h14v10H5Zm3 0V7a4 4 0 0 1 8 0v4',
  check: 'M4 3h16v18H4Zm4 9 3 3 5-6',
}

function ContentBlock({ label, children }) {
  if (!children?.length && typeof children !== 'string') return null
  return <div className="aw-content-block">
    <h4>{label}</h4>
    {Array.isArray(children) ? <ul>{children.map((item, index) => <li key={index}>{item}</li>)}</ul> : <p>{children}</p>}
  </div>
}

function ScamItem({ item, language, copy, elderMode }) {
  const details = <div className="aw-scam-detail">
    <ContentBlock label={copy[20]}>{item.example[language]}</ContentBlock>
    <ContentBlock label={copy[21]}>{item.signs[language]}</ContentBlock>
    <ContentBlock label={copy[22]}>{item.action[language]}</ContentBlock>
  </div>
  if (elderMode) return <article className="aw-scam-item aw-scam-item-static">
    <h4>{item.title[language]}</h4><p className="aw-scam-summary-text">{item.summary[language]}</p>{details}
  </article>
  return <details className="aw-scam-item">
    <summary className="aw-scam-summary">
      <span><strong>{item.title[language]}</strong><span className="aw-scam-summary-text">{item.summary[language]}</span></span>
      <svg className="aw-chevron" viewBox="0 0 24 24" aria-hidden="true"><path d="m9 5 7 7-7 7" /></svg>
    </summary>
    {details}
  </details>
}

function LearningContent({ entry, language, copy, elderMode, children }) {
  if (!entry) return null
  return <div className="aw-learning">
    <section className="aw-learning-goal"><h3>{copy[18]}</h3><p>{entry.learn[language]}</p></section>
    {entry.terms && <section className="aw-learning-group">
      <h3>{copy[26]}</h3>
      {entry.terms.map((term, index) => <section className="aw-learning-section" key={index}>
        <h4>{term.title[language]}</h4><ContentBlock label={copy[19]}>{term.body[language]}</ContentBlock>
        <ContentBlock label={copy[20]}>{term.example[language]}</ContentBlock>
      </section>)}
    </section>}
    {entry.habits && <section className="aw-learning-group">
      <h3>{copy[24]}</h3>
      <ol className="aw-habit-list">{entry.habits.map((habit, index) => <li key={index}><strong>{habit.title[language]}</strong><p>{habit.body[language]}</p></li>)}</ol>
    </section>}
    {entry.scams && <section className="aw-learning-group">
      <h3>{copy[25]}</h3>
      <div className="aw-scam-list">{entry.scams.map((item, index) => <ScamItem key={index} item={item} language={language} copy={copy} elderMode={elderMode} />)}</div>
    </section>}
    {entry.sections?.map((section, index) => <section className="aw-learning-section" key={index}>
      <h3>{section.title[language]}</h3>
      {section.meaning && <ContentBlock label={copy[19]}>{section.meaning[language]}</ContentBlock>}
      {section.example && <ContentBlock label={copy[20]}>{section.example[language]}</ContentBlock>}
      {section.signs && <ContentBlock label={copy[21]}>{section.signs[language]}</ContentBlock>}
      {section.actions && <ContentBlock label={copy[22]}>{section.actions[language]}</ContentBlock>}
    </section>)}
    {children}
    {entry.takeaway && <aside className="aw-takeaway"><h3>{copy[23]}</h3><p>{entry.takeaway[language]}</p></aside>}
  </div>
}

function Checklist({ language, copy }) {
  const [checked, setChecked] = useState({})
  const count = Object.values(checked).filter(Boolean).length
  return <section className="aw-activity">
    <p>{copy[17]}</p>
    {activities.checklist.map((item, index) => <label key={index} className="aw-option">
      <input type="checkbox" checked={Boolean(checked[index])}
        onChange={event => setChecked({ ...checked, [index]: event.target.checked })} />
      {item[language]}
    </label>)}
    <p aria-live="polite">{count} / {activities.checklist.length} {count === activities.checklist.length && copy[9]}</p>
    <progress aria-label={copy[17]} max={activities.checklist.length} value={count} />
  </section>
}

const quizCopy = {
  en: {
    title: 'Cybersecurity Awareness Quiz',
    questionOf: (current, total) => `Question ${current} of ${total}`,
    submitAnswer: 'Submit Answer',
    correct: 'Correct',
    incorrect: 'Incorrect',
    next: 'Next Question',
    viewResults: 'View Results',
    completedTitle: 'Quiz Completed!',
    scoredOutOf: (score, total) => `You scored ${score} out of ${total}`,
    correctAnswers: 'Correct answers',
    incorrectAnswers: 'Incorrect answers',
    reviewAnswers: 'Review Answers',
    retakeQuiz: 'Retake Quiz',
    backToAwareness: 'Back to Awareness',
    yourAnswer: 'Your answer',
    correctAnswer: 'Correct answer',
    reviewTitle: 'Answer Review',
    feedbackHigh: 'Great job! You have strong cybersecurity awareness and know how to spot common online scams.',
    feedbackMid: 'Good effort! You recognize several key risks. Reviewing the explanations will help you stay even safer.',
    feedbackLow: 'Thank you for practicing! Online scams can be tricky, so reviewing each answer will help build safer habits.',
  },
  mm: {
    title: 'ဆိုက်ဘာလုံခြုံရေး အသိပညာ ဉာဏ်စမ်း',
    questionOf: (current, total) => `မေးခွန်း ${current} / ${total}`,
    submitAnswer: 'အဖြေတင်သွင်းရန်',
    correct: 'မှန်ကန်ပါသည်',
    incorrect: 'မှားယွင်းနေပါသည်',
    next: 'နောက်မေးခွန်း',
    viewResults: 'ရလဒ်ကြည့်ရန်',
    completedTitle: 'ဉာဏ်စမ်း ပြီးဆုံးပါပြီ!',
    scoredOutOf: (score, total) => `သင်သည် ${total} မှတ်တွင် ${score} မှတ် ရရှိပါသည်`,
    correctAnswers: 'မှန်ကန်သောအဖြေ',
    incorrectAnswers: 'မှားယွင်းသောအဖြေ',
    reviewAnswers: 'အဖြေများ ပြန်ကြည့်ရန်',
    retakeQuiz: 'ပြန်ဖြေရန်',
    backToAwareness: 'အသိပညာစာမျက်နှာသို့ ပြန်သွားရန်',
    yourAnswer: 'သင်ရွေးချယ်ခဲ့သော အဖြေ',
    correctAnswer: 'မှန်ကန်သော အဖြေ',
    reviewTitle: 'အဖြေများ ပြန်လည်စစ်ဆေးခြင်း',
    feedbackHigh: 'အလွန်ကောင်းပါတယ်! သင့်တွင် ဆိုက်ဘာလုံခြုံရေး အသိပညာ အားကောင်းပြီး အဖြစ်များသော အွန်လိုင်းလိမ်လည်မှုများကို ကောင်းစွာ ခွဲခြားသိမြင်နိုင်ပါတယ်။',
    feedbackMid: 'ကောင်းမွန်သော ကြိုးစားမှုပါ! အဓိကအန္တရာယ်အချို့ကို သိရှိပြီးဖြစ်ပါတယ်။ ရှင်းလင်းချက်များကို ပြန်လေ့လာခြင်းဖြင့် ပိုမိုလုံခြုံစေပါမည်။',
    feedbackLow: 'လေ့ကျင့်ဖြေဆိုပေးသည့်အတွက် ကျေးဇူးတင်ပါတယ်! အွန်လိုင်းလိမ်လည်မှုများသည် လှည့်စားတတ်သဖြင့် အဖြေတစ်ခုချင်းစီကို ပြန်လေ့လာခြင်းက ပိုမိုဘေးကင်းသော အလေ့အကျင့် ဖြစ်စေပါမည်။',
  },
}

const optionLetters = ['A', 'B', 'C', 'D']

function Quiz({ language, headingRef }) {
  const [answers, setAnswers] = useState([])
  const [selectedOption, setSelectedOption] = useState(null)
  const [step, setStep] = useState(0)
  const [reviewing, setReviewing] = useState(false)
  const questions = activities.quiz
  const total = questions.length
  const question = questions[step]
  const answered = answers[step] !== undefined
  const qCopy = quizCopy[language]

  const score = questions.filter((item, index) => answers[index] === item.correct).length
  const incorrect = total - score
  const percentage = total > 0 ? Number(((score / total) * 100).toFixed(2)) : 0
  const resultFeedback = percentage >= 80
    ? qCopy.feedbackHigh
    : percentage >= 50
      ? qCopy.feedbackMid
      : qCopy.feedbackLow

  const handleSelect = (optionIndex) => {
    if (answered) return
    setSelectedOption(optionIndex)
  }

  const handleSubmit = () => {
    if (answered || selectedOption === null) return
    setAnswers(prev => {
      if (prev[step] !== undefined) return prev
      const next = [...prev]
      next[step] = selectedOption
      return next
    })
  }

  const handleNext = () => {
    if (!answered) return
    setSelectedOption(null)
    setStep(step + 1)
  }

  const handleReset = () => {
    setAnswers([])
    setSelectedOption(null)
    setStep(0)
    setReviewing(false)
  }

  if (!question && reviewing) {
    return <div className="quiz-shell">
      <section className="quiz-card quiz-review-panel" aria-labelledby="quiz-review-heading">
        <div className="quiz-review-header">
          <div>
            <h3 id="quiz-review-heading">{qCopy.reviewTitle}</h3>
            <p className="quiz-review-summary">
              {qCopy.scoredOutOf(score, total)} ({percentage}%)
            </p>
          </div>
          <button type="button" className="quiz-btn-secondary" onClick={handleReset}>{qCopy.retakeQuiz}</button>
        </div>
        <div className="quiz-review-list">
          {questions.map((item, index) => {
            const userChoice = answers[index]
            const isCorrect = userChoice === item.correct
            return <article key={index} className="quiz-review">
              <p className="quiz-review-prompt">
                <strong>{index + 1}. {item.prompt[language]}</strong>
              </p>
              <p className={`quiz-review-answer ${isCorrect ? 'is-correct' : 'is-incorrect'}`}>
                <span>{qCopy.yourAnswer}:</span> {item.options[language][userChoice]} ({isCorrect ? qCopy.correct : qCopy.incorrect})
              </p>
              {!isCorrect && <p className="quiz-review-answer is-correct">
                <span>{qCopy.correctAnswer}:</span> {item.options[language][item.correct]}
              </p>}
              <p className="quiz-review-explanation">{item.explanation[language]}</p>
            </article>
          })}
        </div>
        <div className="quiz-review-footer">
          <button type="button" className="quiz-btn-primary" onClick={handleReset}>{qCopy.retakeQuiz}</button>
          <a className="quiz-btn-link" href="#awareness">{qCopy.backToAwareness}</a>
        </div>
      </section>
    </div>
  }

  if (!question) {
    return <div className="quiz-shell">
      <section className="quiz-card quiz-result-card" aria-labelledby="quiz-result-title">
        <div className="quiz-trophy-badge" aria-hidden="true">
          <svg viewBox="0 0 24 24">
            <path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0V4ZM7 6H4v2a3 3 0 0 0 3 3M17 6h3v2a3 3 0 0 1-3 3" />
          </svg>
        </div>
        <h3 id="quiz-result-title" className="quiz-result-heading">{qCopy.completedTitle}</h3>
        <p className="quiz-result-percent" role="status">{percentage}%</p>
        <p className="quiz-result-score">{qCopy.scoredOutOf(score, total)}</p>
        <hr className="quiz-result-divider" />
        <dl className="quiz-result-stats">
          <div className="quiz-stat-row">
            <dt>{qCopy.correctAnswers}</dt>
            <dd className="is-correct">{score}</dd>
          </div>
          <div className="quiz-stat-row">
            <dt>{qCopy.incorrectAnswers}</dt>
            <dd className="is-incorrect">{incorrect}</dd>
          </div>
        </dl>
        <p className="quiz-result-feedback">{resultFeedback}</p>
        <div className="quiz-result-actions-stack">
          <button type="button" className="quiz-btn-secondary" onClick={() => setReviewing(true)}>{qCopy.reviewAnswers}</button>
          <button type="button" className="quiz-btn-primary" onClick={handleReset}>{qCopy.retakeQuiz}</button>
          <a className="quiz-btn-link" href="#awareness">{qCopy.backToAwareness}</a>
        </div>
      </section>
    </div>
  }

  const progressPct = Math.round(((step + 1) / total) * 100)
  const activeOption = answered ? answers[step] : selectedOption

  return <div className="quiz-shell">
    <section className="quiz-card quiz-question" key={step}>
      <header className="quiz-header">
        <div className="quiz-title-row">
          <svg className="quiz-title-icon" viewBox="0 0 24 24" aria-hidden="true">
            <path d="M12 22c6-2 8-7 8-12V5l-8-3-8 3v5c0 5 2 10 8 12Z" />
            <path d="m9 12 2 2 4-4" />
          </svg>
          <h2 ref={headingRef} tabIndex={-1}>{qCopy.title}</h2>
        </div>
        <p className="quiz-counter" aria-live="polite">{qCopy.questionOf(step + 1, total)}</p>
        <div className="quiz-score-track" role="progressbar" aria-valuenow={step + 1} aria-valuemin={1} aria-valuemax={total} aria-label={qCopy.questionOf(step + 1, total)}>
          <span style={{ width: `${progressPct}%` }} />
        </div>
      </header>

      <fieldset className="quiz-fieldset">
        <legend className="quiz-question-text">{question.prompt[language]}</legend>
        <div className="quiz-options-list">
          {question.options[language].map((option, index) => {
            const isSelected = activeOption === index
            const isCorrectOption = index === question.correct
            let stateClass = ''
            if (answered) {
              if (isCorrectOption) stateClass = isSelected ? 'is-correct' : 'is-answer'
              else if (isSelected) stateClass = 'is-incorrect'
            } else if (isSelected) {
              stateClass = 'is-selected'
            }
            const showCheck = answered && isCorrectOption
            const showCross = answered && isSelected && !isCorrectOption
            return <label key={index} className={`quiz-option-pill ${stateClass}`.trim()}>
              <input type="radio" name="aw-answer" checked={isSelected} disabled={answered}
                onChange={() => handleSelect(index)} />
              <span className="quiz-letter-badge" aria-hidden="true">{optionLetters[index]}</span>
              <span className="quiz-option-text">{option}</span>
              {showCheck && <svg className="quiz-status-icon is-correct" viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12 4 4L19 6" /></svg>}
              {showCross && <svg className="quiz-status-icon is-incorrect" viewBox="0 0 24 24" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12" /></svg>}
            </label>
          })}
        </div>
      </fieldset>

      {answered && <div role="status" className="quiz-feedback-wrap" aria-live="polite">
        <p className="quiz-feedback">
          <strong>{answers[step] === question.correct ? qCopy.correct : qCopy.incorrect}</strong> · {question.explanation[language]}
        </p>
      </div>}

      <div className={`quiz-footer ${answered ? 'is-next' : 'is-submit'}`}>
        {!answered ? (
          <button type="button" className="quiz-btn-primary quiz-btn-full" disabled={selectedOption === null} onClick={handleSubmit}>
            {qCopy.submitAnswer}
          </button>
        ) : (
          <button type="button" className="quiz-btn-primary" onClick={handleNext}>
            {step + 1 === total ? qCopy.viewResults : qCopy.next}
            <span aria-hidden="true"> →</span>
          </button>
        )}
      </div>
    </section>
  </div>
}

export default function Awareness({ language, elderMode }) {
  const [selected, setSelected] = useState(() => location.hash.startsWith('#awareness/') ? location.hash.slice('#awareness/'.length) : null)
  const [query, setQuery] = useState('')
  const heading = useRef(null)
  const restoreFocus = useRef(null)
  const copy = labels[language]
  const current = selected && topics.find(topic => topic.id === selected)
  const learningEntry = selected && learning[selected]
  useEffect(() => {
    const syncArticle = () => setSelected(location.hash.startsWith('#awareness/') ? location.hash.slice('#awareness/'.length) : null)
    window.addEventListener('hashchange', syncArticle)
    syncArticle()
    return () => window.removeEventListener('hashchange', syncArticle)
  }, [])
  const words = query.normalize('NFC').toLowerCase().trim().split(/\s+/)
  const matches = topics.filter(topic => topic.id !== 'quiz' && topic.id !== '10').filter(topic => {
    const searchable = (JSON.stringify(topic) + ' ' + (activities.keywords[topic.id] || '')).normalize('NFC').toLowerCase()
    return words.every(word => searchable.includes(word))
  })
  useLayoutEffect(() => {
    if (selected) heading.current?.focus()
    else if (restoreFocus.current) document.getElementById('aw-topic-' + restoreFocus.current)?.focus()
  }, [selected])
  return <section className={'aw-content' + (elderMode ? ' aw-elder' : '')} lang={language === 'mm' ? 'my' : 'en'}>
    <header className="aw-toolbar">
      <div><p className="aw-breadcrumb">ViberGuard / {copy[0]}</p><h1>{copy[0]}</h1><p>{language === 'mm' ? 'အွန်လိုင်းအန္တရာယ်များကို လေ့လာ၊ ခွဲခြားပြီး ကာကွယ်ပါ။' : 'Learn, recognize and prevent online threats.'}</p></div>
      <div className="aw-actions">
        <a className="aw-download" href={import.meta.env.BASE_URL + 'awareness-guide.pdf'} download="ViberGuard_Cybersecurity_Awareness_EN_MM.pdf">{copy[5]}</a>
      </div>
    </header>
    <aside className="aw-welcome"><span>{copy[27]}</span><h2>{language === 'mm' ? 'အသိပညာရှိပါ။ လုံခြုံစွာနေပါ။' : 'Stay informed. Stay protected.'}</h2><p>{language === 'mm' ? 'တုံ့ပြန်မှုမပြုမီ လိမ်လည်မှုကို ခွဲခြားပြီး လုံခြုံသော အလေ့အကျင့်များ တည်ဆောက်ပါ။' : 'Build safer digital habits and recognize scams before responding.'}</p></aside>
    {current && <a className="aw-topics-link" href="#awareness" onClick={() => setSelected(null)}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m14 18-6-6 6-6" /></svg>{copy[4]}</a>}
    {current ? (selected === 'quiz' ? <Quiz language={language} headingRef={heading} /> : <article className="aw-card aw-reading">
      <h2 ref={heading} tabIndex={-1}>{current.title[language]}</h2>
      <p className="aw-introduction">{current.description[language]}</p>
      <LearningContent entry={learningEntry} language={language} copy={copy} elderMode={elderMode}>
        {selected === '10' && <Checklist language={language} copy={copy} />}
      </LearningContent>
      {!elderMode && Boolean(current.sources?.length) && <details className="aw-references">
        <summary>{copy[6]}</summary>
        <ol>{current.sources.map(id => <li key={id}><a href={guide.references[id - 1]}>{guide.references[id - 1]}</a></li>)}</ol>
      </details>}
    </article>) : <>
      <input className="aw-search" type="search" value={query} placeholder={copy[1]} aria-label={copy[1]}
        onChange={event => setQuery(event.target.value)} />
      <h2 className="aw-section-title">{language === 'mm' ? 'အသိပညာ အကြောင်းအရာများ' : 'Explore knowledge base'}</h2>
      {!matches.length && <p role="status" className="aw-card">{copy[2]}</p>}
      <div className="aw-grid">
        {matches.map(topic => <article key={topic.id} className="aw-card">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d={paths[symbols[topics.indexOf(topic)]]} /></svg>
          <h2>{topic.title[language]}</h2>
          <p>{topic.description[language]}</p>
          <button type="button" id={'aw-topic-' + topic.id} aria-label={copy[3] + ' · ' + topic.title[language]}
            onClick={() => { restoreFocus.current = topic.id; setSelected(topic.id) }}>{copy[3]}</button>
        </article>)}
      </div>
      <h2 className="aw-section-title">{language === 'mm' ? 'လေ့လာရေး လှုပ်ရှားမှုများ' : 'Learning activities'}</h2>
      <div className="aw-grid aw-activities">
        {[topics[9], quizTopic].map(topic => <article key={topic.id} className="aw-card"><h2>{topic.title[language]}</h2><p>{topic.description[language]}</p><a className="aw-read-link" href={'#awareness/' + topic.id}>{copy[3]} <span aria-hidden="true">→</span></a></article>)}
      </div>
    </>}
  </section>
}
