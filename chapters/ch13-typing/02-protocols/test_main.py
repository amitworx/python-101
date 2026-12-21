from pathlib import Path

from main import ChatModel, EchoModel, ScriptedModel, close_all, summarise
from mypy import api

HERE = Path(__file__).parent


def test_any_object_with_complete_works():
    assert summarise(EchoModel(), "hi").startswith("[echo] You said: Summarise")


def test_scripted_model_records_prompts():
    model = ScriptedModel(answers=["  short  "])
    assert summarise(model, "long text") == "[scripted] short"
    assert model.prompts == ["Summarise in one line:\nlong text"]


def test_runtime_checkable():
    assert isinstance(ScriptedModel([]), ChatModel)
    assert not isinstance(object(), ChatModel)


def test_close_all():
    class Thing:
        closed = False

        def close(self) -> None:
            self.closed = True

    things = [Thing(), Thing()]
    assert close_all(things) == 2 and all(t.closed for t in things)


def test_mypy():
    out, _, status = api.run([str(HERE / "main.py"), "--strict", "--no-incremental"])
    assert status == 0, out
    out, _, status = api.run(
        [str(HERE / "mistakes.py"), "--strict", "--no-incremental"]
    )
    assert status == 1
    assert (
        'Argument 1 to "summarise" has incompatible type "TypoModel"; expected "ChatModel"'
        in out
    )
