






import random

def guess_the_number():
    secret_number = random.randint(1, 111)
    attempts = 0

    print("=== Игра: Угадай число от 1 до 100 ===")
    print("Компьютер загадал число. Попробуйте его отгадать!\n")

    while True:
        user_input = input("Введите ваше число (или 'exit' для выхода): ").strip()

        if user_input.lower() == 'exit':
            print(f"Игра окончена. Было загадано число {secret_number}.")
            break

        if not user_input.isdigit():
            print("Ошибка: введите целое положительное число.")
            continue

        guess = int(user_input)
        attempts += 1

        if guess < secret_number:
            print("Больше! Попробуйте ещё раз.")
        elif guess > secret_number:
            print("Меньше! Попробуйте ещё раз.")
        else:
            print(f"\n Поздравляю! Вы угадали число {secret_number} за {attempts} попыток!")
            break

if __name__ == "__main__":
    guess_the_number()











