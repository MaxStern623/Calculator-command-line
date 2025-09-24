import builtins
import io
import sys
import pytest

from calculator import cli
import runpy


def run_main_expr(capsys, expr):
    # run main with single-expression flag
    rc = cli.main(["-e", expr])
    captured = capsys.readouterr()
    return rc, captured.out, captured.err


@pytest.mark.parametrize(
    "expr,expected",
    [
        ("1+2", "3"),
        ("5/2", str(5/2)),
    ],
)
def test_main_expr(expr, expected, capsys):
    rc, out, err = run_main_expr(capsys, expr)
    assert rc == 0
    assert expected in out.strip()


def test_main_expr_invalid(capsys):
    rc, out, err = run_main_expr(capsys, "import os")
    assert rc == 1
    assert "Error:" in err


def test_prompt_number_valid(monkeypatch):
    inputs = iter(["", "notnum", "3.14"])
    monkeypatch.setattr('builtins.input', lambda prompt='': next(inputs))
    val = cli._prompt_number('> ')
    assert isinstance(val, float)
    assert val == pytest.approx(3.14)


def test_repl_add(monkeypatch, capsys):
    # simulate choosing Add, entering 2 numbers, then Exit
    inputs = iter(["1", "2", "3", "0"])  # op 1, a=2, b=3, then exit
    monkeypatch.setattr('builtins.input', lambda prompt='': next(inputs))
    # run repl (it will exit when '0' chosen)
    cli.repl()
    captured = capsys.readouterr()
    assert "Add result: 5" in captured.out


def test_repl_invalid_choice_then_exit(monkeypatch, capsys):
    inputs = iter(["x", "0"])  # invalid, then exit
    monkeypatch.setattr('builtins.input', lambda prompt='': next(inputs))
    cli.repl()
    captured = capsys.readouterr()
    assert "Invalid choice" in captured.out


def test_repl_empty_choice_then_exit(monkeypatch, capsys):
    inputs = iter(["", "0"])  # empty input, then exit
    monkeypatch.setattr('builtins.input', lambda prompt='': next(inputs))
    cli.repl()
    captured = capsys.readouterr()
    # nothing crashed; menu printed at least once
    assert "Choose an operation:" in captured.out


def test_repl_division_by_zero(monkeypatch, capsys):
    inputs = iter(["4", "5", "0", "0"])  # divide, 5 / 0, then exit
    monkeypatch.setattr('builtins.input', lambda prompt='': next(inputs))
    cli.repl()
    captured = capsys.readouterr()
    assert "division by zero" in captured.out


def test_repl_evaluate_error_path(monkeypatch, capsys):
    # simulate evaluate raising an exception to hit error computing result
    def fake_eval(expr):
        raise Exception("boom")

    monkeypatch.setattr(cli, 'evaluate', fake_eval)
    inputs = iter(["1", "2", "3", "0"])  # add, but fake_eval will raise
    monkeypatch.setattr('builtins.input', lambda prompt='': next(inputs))
    cli.repl()
    captured = capsys.readouterr()
    assert "Error computing result: boom" in captured.out


def test_run_module_main(monkeypatch):
    # ensure argparse doesn't see pytest CLI args when running module
    monkeypatch.setattr(sys, 'argv', ['python',])
    # patch repl so run_module doesn't block
    monkeypatch.setattr('calculator.cli.repl', lambda: None)
    # running the module should not raise
    with pytest.raises(SystemExit) as exc:
        runpy.run_module('calculator', run_name='__main__')
    assert exc.value.code == 0


def test_prompt_number_propagates_eof_and_keyboard(monkeypatch):
    # EOFError
    def eof(_=None):
        raise EOFError

    monkeypatch.setattr('builtins.input', eof)
    with pytest.raises(EOFError):
        cli._prompt_number('> ')

    # KeyboardInterrupt
    def kb(_=None):
        raise KeyboardInterrupt

    monkeypatch.setattr('builtins.input', kb)
    with pytest.raises(KeyboardInterrupt):
        cli._prompt_number('> ')


def test_repl_handles_eof_in_numbers(monkeypatch, capsys):
    # choose Add, then EOF during first number
    def seq(prompt=''):
        if 'Operation' in prompt:
            return '1'
        raise EOFError

    monkeypatch.setattr('builtins.input', seq)
    cli.repl()
    captured = capsys.readouterr()
    assert 'Input closed. Exiting.' in captured.out


def test_repl_handles_keyboard_in_numbers(monkeypatch, capsys):
    # choose Add, then KeyboardInterrupt during first number
    calls = {'i':0}

    def seq(prompt=''):
        calls['i'] += 1
        if calls['i'] == 1:
            return '1'
        raise KeyboardInterrupt

    monkeypatch.setattr('builtins.input', seq)
    cli.repl()
    captured = capsys.readouterr()
    assert 'Interrupted. Returning to menu.' in captured.out


def test_main_coverage_runs(monkeypatch):
    # simulate running pytest via the --coverage flag; ensure return code is propagated
    called = {}

    def fake_run(cmd, **kwargs):
        called['cmd'] = cmd
        return type('R', (), {'returncode': 7})()

    monkeypatch.setattr('subprocess.run', fake_run)
    rc = cli.main(['--coverage'])
    assert rc == 7
    # ensure coverage flags are included in the invoked command
    assert any('--cov-fail-under=100' in str(part) for part in called['cmd'])


