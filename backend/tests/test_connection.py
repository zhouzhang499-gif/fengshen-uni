"""
connection.py ConnectionManager 测试
覆盖: save_snapshot, rollback, get_lock, delete from repo
"""
import unittest
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.connection import ConnectionManager
from app.models.profile import CharacterProfile
import asyncio

class TestSnapshotAndRollback(unittest.IsolatedAsyncioTestCase):
    """快照保存与回滚测试"""

    async def asyncSetUp(self):
        self.mgr = ConnectionManager()
        self.device = "test_device"
        # Ensure we start with a clean state in the repo for this test
        self.mgr.repo.snapshots[self.device] = []

    async def test_save_snapshot(self):
        """保存快照后应能取回"""
        profile = CharacterProfile(name="A", age=16)
        await self.mgr.save_snapshot(self.device, profile)
        snaps = self.mgr.repo.snapshots.get(self.device, [])
        self.assertEqual(len(snaps), 1)
        self.assertEqual(snaps[0]["name"], "A")

    async def test_snapshot_is_deep_copy(self):
        """快照应为深拷贝，修改原 profile 不影响快照"""
        profile = CharacterProfile(name="A", age=16)
        await self.mgr.save_snapshot(self.device, profile)
        profile.name = "B"
        snaps = self.mgr.repo.snapshots.get(self.device, [])
        self.assertEqual(snaps[0]["name"], "A")

    async def test_snapshot_max_10(self):
        """快照最多保留 10 步"""
        for i in range(15):
            p = CharacterProfile(name=f"Snap_{i}")
            await self.mgr.save_snapshot(self.device, p)
        snaps = self.mgr.repo.snapshots.get(self.device, [])
        self.assertEqual(len(snaps), 10)
        # 最早的 5 个应被丢弃
        self.assertEqual(snaps[0]["name"], "Snap_5")

    async def test_rollback_returns_previous(self):
        """回滚应返回前一个状态"""
        p1 = CharacterProfile(name="状态1", age=16)
        p2 = CharacterProfile(name="状态2", age=20)
        await self.mgr.save_snapshot(self.device, p1)
        await self.mgr.save_snapshot(self.device, p2)

        result = await self.mgr.rollback(self.device)
        self.assertIsNotNone(result)
        self.assertEqual(result["name"], "状态1")

    async def test_rollback_empty_returns_none(self):
        """无快照时回滚返回 None"""
        result = await self.mgr.rollback(self.device)
        self.assertIsNone(result)

    async def test_rollback_single_snapshot_returns_none(self):
        """只有一个快照时回滚返回 None（弹出唯一快照后栈空）"""
        p = CharacterProfile(name="唯一")
        await self.mgr.save_snapshot(self.device, p)
        result = await self.mgr.rollback(self.device)
        self.assertIsNone(result)

    async def test_double_rollback(self):
        """连续回滚两次应继续往回退"""
        for i in range(4):
            await self.mgr.save_snapshot(self.device, CharacterProfile(name=f"S{i}"))

        r1 = await self.mgr.rollback(self.device)
        self.assertEqual(r1["name"], "S2")
        r2 = await self.mgr.rollback(self.device)
        self.assertEqual(r2["name"], "S1")


class TestGetLock(unittest.TestCase):
    """并发锁测试"""

    def test_get_lock_creates_new(self):
        mgr = ConnectionManager()
        lock = mgr.get_lock("dev_1")
        self.assertIsNotNone(lock)

    def test_get_lock_returns_same(self):
        """同一设备应返回同一把锁"""
        mgr = ConnectionManager()
        lock1 = mgr.get_lock("dev_1")
        lock2 = mgr.get_lock("dev_1")
        self.assertIs(lock1, lock2)

    def test_different_devices_different_locks(self):
        mgr = ConnectionManager()
        lock1 = mgr.get_lock("dev_1")
        lock2 = mgr.get_lock("dev_2")
        self.assertIsNot(lock1, lock2)


class TestDisconnect(unittest.IsolatedAsyncioTestCase):
    """断开连接清理测试"""

    async def test_disconnect_preserves_snapshots(self):
        """断开连接不应删除快照（支持重连恢复）"""
        mgr = ConnectionManager()
        device = "dev_test_disconnect"
        await mgr.save_snapshot(device, CharacterProfile(name="A"))
        mgr.last_activity[device] = 12345
        mgr.client_locks[device] = mgr.get_lock(device)

        mgr.disconnect(device)

        # 快照应保留
        self.assertIn(device, mgr.repo.snapshots)
        # 活跃记录和锁应被清理
        self.assertNotIn(device, mgr.last_activity)
        self.assertNotIn(device, mgr.client_locks)


if __name__ == '__main__':
    unittest.main()
