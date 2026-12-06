unique_id = None
def youtube_id(url):
    if  "watch?v=" in url :
        a = url.split("v=")
        unique_id = a[-1]
        if len(unique_id) ==11:
            return unique_id
        else:
         return None
    elif "youtu.be/" in url or "/shorts/" in url:
        b = url.split("/")
        unique_id = b[-1]
        if len(unique_id) == 11:
            return unique_id
        else:
         return None
    else:
     return None



def validate_quiz(questions,problem):
   good_questions = []
   problems = []
   for i , question in enumerate(questions , start=1):
      options = question["options"]
      correct_idx = question["correct_index"]
      unique_options = {opt.strip().lower() for opt in options}
   if len(options) != 4:
          problems.append(f"Question {i} does not have exactly 4 options.")
   elif len(unique_options) != 4:
          problems.append(f"Question {i} has duplicate options.")
   elif not (0 <= correct_idx < 4):
          problems.append(f"Question {i} has an invalid correct answer index.")
   else:
          good_questions.append(question)
   return good_questions, problems


def grade_quiz(questions, answers):
    score = 0
    results = []
    for a , b in zip(questions, answers):
        correct_idx = a["correct_index"]
        is_correct = (b == correct_idx)
        if is_correct:
            score += 1
        results.append({
            "question": a["question"],
            "your_answer": b,
            "correct_answer": correct_idx,
            "is_correct": is_correct,
            "explanation": a.get("explanation", "")
        })
    return score, results


def friendly_error(error):
    error_1 = ["429, quota or resource_exhausted","private, unlisted, permission, not found or 400"]
    if error_1[0] :
        str(error_1)[0].lower()
        return "Too many requests. Wait a minute and try again."
    elif error_1[1]:
        str(error_1)[1].lower()
        return "Couldn't read this video. Make sure it's a public YouTube video."
    else:
       return "Something went wrong: {error}" 



def summarise_log(log):
    total_calls = len(log)
    total_tokens = 0
    total_seconds = 0
    for entry in log:
        total_tokens += (entry["input_tokens"] + entry["output_tokens"])
        total_seconds += entry["seconds"]
        total_seconds = round(total_seconds,1)
        return total_calls,total_seconds,total_tokens