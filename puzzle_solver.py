import argparse
import re

# - додаткові ідеї
# - Backtracking: https://en.wikipedia.org/wiki/Backtracking
# - Пошук у глибину: https://en.wikipedia.org/wiki/Depth-first_search


class Result:
    def __init__(self, route):
        self.chain = route

    @property
    def used_count(self):
        return len(self.chain)

    @property
    def exact(self):
        return True

    @property
    def merged_number(self):
        return join_fragments(self.chain)


def parse_fragments(text):
    found_numbers = re.findall(r"\d+", text)

    for item in found_numbers:
        if len(item) < 2:
            raise ValueError("Кожен фрагмент має містити щонайменше 2 цифри")

    return found_numbers


def read_fragments(file_name):
    with open(file_name, "r", encoding="utf-8") as file:
        return parse_fragments(file.read())


def join_fragments(chain):
    if not chain:
        return ""

    glued = chain[0]
    for piece in chain[1:]:
        glued += piece[2:]

    return glued


def is_better(route, best_route):
    route_answer = join_fragments(route)
    old_answer = join_fragments(best_route)

    if len(route) != len(best_route):
        return len(route) > len(best_route)

    if len(route_answer) != len(old_answer):
        return len(route_answer) > len(old_answer)

    return route_answer > old_answer


def find_longest_puzzle(fragments):
    # Для кожної пари перших цифр зберігаємо індекси фрагментів, які можуть
    # починатися з цієї пари. Так пошук не переглядає весь список щоразу.
    variants_by_head = {}
    for pos, piece in enumerate(fragments):
        head = piece[:2]
        variants_by_head.setdefault(head, []).append(pos)

    best_route = []
    busy = [False] * len(fragments)

    def count_possible_from(tail):
        """Груба верхня межа для відсікання: скільки ще фрагментів досяжні."""

        stack = [tail]
        checked_pairs = set()
        maybe_next = set()

        while stack:
            pair = stack.pop()
            if pair in checked_pairs:
                continue

            checked_pairs.add(pair)

            for pos in variants_by_head.get(pair, []):
                if busy[pos]:
                    continue

                maybe_next.add(pos)
                stack.append(fragments[pos][-2:])

        return len(maybe_next)

    def search(route, tail):
        nonlocal best_route

        if is_better(route, best_route):
            best_route = route[:]

        # Якщо навіть усі досяжні невикористані фрагменти не покращать рекорд,
        # цю гілку можна не продовжувати.
        if len(route) + count_possible_from(tail) < len(best_route):
            return

        for pos in variants_by_head.get(tail, []):
            if busy[pos]:
                continue

            busy[pos] = True
            route.append(fragments[pos])

            search(route, fragments[pos][-2:])

            route.pop()
            busy[pos] = False

    # Старт може бути будь-яким, тому пробуємо кожен фрагмент як перший.
    for pos, piece in enumerate(fragments):
        busy[pos] = True
        search([piece], piece[-2:])
        busy[pos] = False

    return Result(best_route)


def merge_chain(values):
    return find_longest_puzzle(list(values)).merged_number


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", help="файл із фрагментами головоломки")
    parser.add_argument("--chain-only", action="store_true")
    args = parser.parse_args()

    pieces = read_fragments(args.file)
    result = find_longest_puzzle(pieces)

    if args.chain_only:
        print(result.merged_number)
        return

    print("Використано фрагментів:", result.used_count, "/", len(pieces))
    print("Ланцюжок:")
    print(" -> ".join(result.chain))
    print("Відповідь:")
    print(result.merged_number)


if __name__ == "__main__":
    main()
