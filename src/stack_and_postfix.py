

class EmptyStackError(Exception):
    pass


class MismatachedParenthesesError(Exception):
    pass


class Stack(object):

    def __init__(self):
        self._data = []

    def __len__(self):
        return len(self._data)

    def is_empty(self):
        return 0 == self.__len__()

    def top(self):
        if self.is_empty():
            raise EmptyStackError("Stack is empty!")
        return self._data[-1]

    def pop(self):
        if self.is_empty():
            raise EmptyStackError("Stack is empty!")
        return self._data.pop(-1)

    def push(self, element):
        self._data.append(element)


priority = {
    "&": 1,
    "|": 1,
    "_": 2,
}


def infix_to_postfix(tokens):
    result = []
    stack = Stack()

    for token in tokens:
        # operandi se pravo dodaju na rezultat
        if token not in priority.keys() and token not in "()":
            result.append(token)

        # operacije se na osnovu priorite guraju na stack
        elif token in priority.keys():
            while not stack.is_empty() and stack.top() in priority.keys() and priority[token] <= priority[stack.top()]:
                result.append(stack.pop())
            stack.push(token)

        # zagradama dobijamo pod stack
        elif token == "(":
            stack.push(token)
        elif token == ")":
            while not stack.is_empty() and stack.top() != "(":
                result.append(stack.pop())
            if not stack.is_empty() and stack.top() == "(":
                stack.pop()
            else:
                raise MismatachedParenthesesError("Mismatched parentheses in the expression!")

    # praznjenje stacka operacijama, ako se naidje na otovorenu zagradu, znaci da nije zatvorena (greska)
    while not stack.is_empty():
        if stack.top() in priority.keys():
            result.append(stack.pop())
        else:
            raise MismatachedParenthesesError("Mismatched parentheses in the expression!")

    # vraca listu stringova u postfixnoj notaciji
    return result


def calculate_postfix(token_list, trie):
    stack = Stack()
    not_wanted = []

    for token in token_list:
        if token not in priority.keys():
            stack.push(trie.search(token.lower())[0])
        else:
            # Unary operation
            if token == "_":
                x = stack.pop()
                # print(x)
                for key, positions in x.items():
                    not_wanted.append(key)

            # Binary operations
            else:
                x = stack.pop()
                y = stack.pop()

                z = {}

                if token == "&":
                    for key in set(x.keys()).intersection(set(y.keys())):
                        z[key] = list(set(x[key]).union(set(y[key])))

                elif token == "|":
                    for key in set(x.keys()).union(set(y.keys())):
                        if key in x and key in y:
                            z[key] = list(set(x[key]).union(set(y[key])))
                        elif key in x:
                            z[key] = x[key]
                        else:
                            z[key] = y[key]

                stack.push(z)

    result = stack.pop()
    # print(not_wanted)
    if not_wanted:
        for page in not_wanted:
            if page in result:
                result.pop(page)

    # print(result)
    return result
