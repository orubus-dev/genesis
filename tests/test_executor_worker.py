from unittest.mock import Mock

import pytest

from genesis.runtime.executor import TaskExecutor


def test_worker_exit_without_reply_reports_which_action_failed(tmp_path, monkeypatch):
    context = Mock()
    parent, child = Mock(), Mock()
    context.Pipe.return_value = (parent, child)
    context.Process.return_value.is_alive.return_value = False
    parent.poll.return_value = True
    parent.recv.side_effect = EOFError
    monkeypatch.setattr("genesis.runtime.executor.multiprocessing.get_context", lambda _: context)
    executor = TaskExecutor(Mock(home=tmp_path))

    with pytest.raises(RuntimeError, match="record_observation.*worker exited"):
        executor._run_isolated("sample", "record_observation", {"text": "example"}, 1.0)
    parent.close.assert_called_once()
    child.close.assert_called_once()
