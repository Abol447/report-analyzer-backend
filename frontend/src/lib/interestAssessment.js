export function assessmentProgress(bank, answers) {
  return bank.categories.flatMap(category => category.questions)
    .filter(question => Number.isInteger(answers[question.id]) && answers[question.id] >= 1 && answers[question.id] <= 5).length;
}

export function assessmentPayload(bank, answers, attemptId) {
  const questions = bank.categories.flatMap(category => category.questions);
  if (assessmentProgress(bank, answers) !== questions.length) throw new Error('به همهٔ ۶۰ سؤال پاسخ بدهید.');
  return { bank_version: bank.version, ...(attemptId ? { attempt_id: attemptId } : {}), confirmed: true, answers: questions.map(question => ({
    question_id: question.id, value: answers[question.id],
  })) };
}

export function shuffledQuestions(bank, random = Math.random) {
  const questions = bank.categories.flatMap(category => category.questions);
  for (let index = questions.length - 1; index > 0; index--) {
    const target = Math.floor(random() * (index + 1));
    [questions[index], questions[target]] = [questions[target], questions[index]];
  }
  return questions;
}
