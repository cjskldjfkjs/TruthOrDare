from google import genai

client = genai.Client()
VALID_STATES = {"truth", "dare", None}
LEVELS = {1: "hot", 2: "crazy", 3: "18+"}


def request():
    while True:
        res = input("What level?\n [1-hot, 2-crazy, 3-18+]\n").strip()
        try:
            level = int(res)
            if level not in (1, 2, 3):
                raise ValueError("The level is not valid, choose from [1-hot, 2-crazy, 3-18+]")
            return level
        except ValueError as e:
            print(f"Invalid input: {e}")


def get_choice(last_choice):
    if last_choice not in VALID_STATES:
        raise ValueError("The last state is not valid")
    user_input = input("Truth or dare?\n").strip().lower()
    if last_choice == "truth" and user_input == "truth":
        print("Cannot do truth 2 times in a row!")
        last_choice = "dare"
    else:
        last_choice = "truth"
    return last_choice


def generate_prompt(level, choice, used_prompts):
    level_name = LEVELS[level]
    avoid_text = f" Do not repeat any of these: {used_prompts}." if used_prompts else ""

    prompt = (
        f"Generate one {choice} for a game of Truth or Dare with {level_name} difficulty.{avoid_text} "
        f"Reply with ONLY the {choice} itself, no extra commentary."
    )

    while True:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )
        text = response.text.strip()

        if text not in used_prompts:
            used_prompts.add(text)
            return text


def main():
    last_choice = None
    used_prompts = set()
    while True:
        level = request()
        last_choice = get_choice(last_choice)
        generated_prompt = generate_prompt(level, last_choice, used_prompts)

        print(f"\n[{last_choice.upper()}] {generated_prompt}\n")

        answer = input("Another round? Y/N\n").strip()
        if answer.lower() != "y":
            break


if __name__ == "__main__":
    main()