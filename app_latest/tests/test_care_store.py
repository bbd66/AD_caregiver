from datetime import datetime

from db.care_store import CareStore


def test_record_task_and_source_round_trip(tmp_path):
    store = CareStore(str(tmp_path / "care.db"))
    store.initialize()
    record = store.create_record(
        {
            "user_id": 1,
            "care_recipient": "奶奶",
            "raw_text": "上午吃了半碗粥，下午三点提醒喝水。",
            "occurred_at": datetime.now().astimezone().isoformat(),
            "events": [{"category": "进食", "description": "吃了半碗粥", "occurred_at": None}],
            "observations": [],
            "tasks": [{"title": "下午三点喝水", "due_at": None, "assignee": "小王", "priority": "中"}],
            "handoff_note": "关注饮水",
            "safety_flags": [],
            "confidence": 0.9,
            "confirmed_by": "测试者",
        }
    )
    assert record["confirmed"] is True
    assert record["tasks"][0]["title"] == "下午三点喝水"
    tasks = store.list_tasks(1)
    updated = store.update_task(tasks[0]["id"], {"status": "已完成"})
    assert updated["status"] == "已完成"
    source = store.create_source(
        {"user_id": 1, "title": "填写说明", "content": "记录时间、事件和后续待办。", "source_ref": "团队资料"}
    )
    assert source["title"] == "填写说明"
    assert len(store.list_sources(1)) == 1
