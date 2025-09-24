"""Command-line interface for the calculator."""
import argparse
import sys

from .core import evaluate


def _prompt_number(prompt):
    while True:
        try:
            s = input(prompt).strip()
        except EOFError:
            raise
        except KeyboardInterrupt:
            raise
        if not s:
            print("Please enter a number.")
            continue
        try:
            if '.' in s or 'e' in s or 'E' in s:
                return float(s)
            return int(s)
        except ValueError:
            print("Invalid number. Try again.")


def repl():
    """Menu-driven REPL that prompts for operations and operands.

    Provides clear prompts, input validation and error handling.
    """
    menu = {
        '1': ('Add', '+'),
        '2': ('Subtract', '-'),
        '3': ('Multiply', '*'),
        '4': ('Divide', '/'),
        '0': ('Exit', None),
    }

    print("Calculator — interactive mode. Ctrl-C or choose 0 to exit.")
    try:
        while True:
            print('\nChoose an operation:')
            for key in sorted(menu.keys()):
                print(f"  {key}) {menu[key][0]}")

            choice = input('Operation> ').strip()
            if not choice:
                continue
            if choice not in menu:
                print("Invalid choice — enter one of:", ",".join(sorted(menu.keys())))
                continue
            if choice == '0':
                print('Goodbye')
                break

            # no free-form expression option in the interactive menu

            # binary operations
            opname, op_sym = menu[choice]
            try:
                a = _prompt_number('First number> ')
                b = _prompt_number('Second number> ')
            except EOFError:
                print('\nInput closed. Exiting.')
                break
            except KeyboardInterrupt:
                print('\nInterrupted. Returning to menu.')
                continue

            # handle division by zero early
            if op_sym == '/' and b == 0:
                print('Error: division by zero is undefined.')
                continue

            expr = f"{a} {op_sym} {b}"
            try:
                res = evaluate(expr)
                print(f"{opname} result: {res}")
            except Exception as e:
                print('Error computing result:', e)
    except KeyboardInterrupt:
        print('\nInterrupted. Goodbye.')


def main(argv=None):
    parser = argparse.ArgumentParser(prog="calculator")
    parser.add_argument('-e', '--expr', help='evaluate single expression')
    parser.add_argument('--coverage', action='store_true', help='run test suite with coverage')
    args = parser.parse_args(argv)
    if args.coverage:
        # Run pytest with coverage and fail if coverage < 100%
        import subprocess
        cmd = [
            sys.executable,
            '-m',
            'pytest',
            '--cov=calculator',
            '--cov-fail-under=100',
            '--cov-report=term-missing',
        ]
        rc = subprocess.run(cmd).returncode
        return rc

    if args.expr:
        try:
            res = evaluate(args.expr)
            print(res)
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
        return 0

    repl()
    return 0
