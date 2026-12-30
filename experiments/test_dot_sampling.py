import unittest

from dot_sampling import sample_line, sample_polyline

class TestSampleLine(unittest.TestCase):

    def test_exact_spacing(self):
        self.assertEqual(
            sample_line((0, 0), (9, 0), 3),
            [(0, 0), (3, 0), (6, 0), (9, 0)],
        )

    def test_adjusted_spacing(self):
        self.assertEqual(
            sample_line((0, 0), (11, 0), 3),
            [(0, 0), (2.75, 0), (5.5, 0),
             (8.25, 0), (11, 0)],
        )

    def test_diagonal(self):
        self.assertEqual(
            sample_line((0, 0), (3, 4), 2.5),
            [(0, 0), (1.5, 2), (3, 4)],
        )

    def test_short_line(self):
        self.assertEqual(
            sample_line((0, 0), (1, 0), 3),
            [(0, 0), (1, 0)],
        )

    def test_zero_length(self):
        self.assertEqual(
            sample_line((1, 2), (1, 2), 3),
            [(1, 2)],
        )

    def test_invalid_spacing(self):
        for spacing in (0, -1, float("inf"), float("nan")):
            with self.subTest(spacing=spacing):
                with self.assertRaises(ValueError):
                    sample_line((0, 0), (1, 0), spacing)

    def test_invalid_start(self):
        for v in (float("nan"), float("inf"), -float("inf")):
            for start in ((v, 0), (0, v)):
                with self.subTest(start=start):
                    with self.assertRaises(ValueError):
                        sample_line(start, (1, 1), 1)

    def test_invalid_end(self):
        for v in (float("nan"), float("inf"), -float("inf")):
            for end in ((v, 0), (0, v)):
                with self.subTest(end=end):
                    with self.assertRaises(ValueError):
                        sample_line((0, 0), end, 1)

    def test_length_overflow(self):
        with self.assertRaises(ValueError):
            sample_line((-1e308, 0), (1e308, 0), 1)

        with self.assertRaises(ValueError):
            sample_line((0, 0), (1.5e308, 1.5e308), 1)

    def test_point_limit(self):
        # 上限ちょうどの点数は許容する。
        self.assertEqual(
            len(sample_line((0, 0), (9, 0), 3, max_points=4)),
            4,
        )

        # 上限を超える場合は拒否する。
        with self.assertRaises(ValueError):
            sample_line((0, 0), (9, 0), 3, max_points=3)

    def test_ratio_overflow(self):
        # 有限値同士の除算によるオーバーフローを検出する。
        with self.assertRaises(ValueError):
            sample_line((0, 0), (1e308, 0), 1e-308)

    def test_ratio_underflow(self):
        # アンダーフロー時も始点と終点を保持する。
        self.assertEqual(
            sample_line((0, 0), (1e-308, 0), 1e308),
            [(0, 0), (1e-308, 0)],
        )

    def test_invalid_max_points(self):
        # 不正な上限値を拒否する。
        for limit in (0, -1, 1.5, True):
            with self.subTest(limit=limit):
                with self.assertRaises(ValueError):
                    sample_line((0, 0), (1, 0), 1, limit)

    def test_max_points_one(self):
        # 長さ0の線分は1点だけなので、上限1で生成できる。
        self.assertEqual(
            sample_line((1, 2), (1, 2), 3, max_points=1),
            [(1, 2)],
        )

        # 長さが0より大きい線分は2点必要なので拒否する。
        with self.assertRaises(ValueError):
            sample_line((0, 0), (1, 0), 3, max_points=1)

    def test_default_max_points_boundary(self):
        # デフォルト上限と同じ100,000点なら生成できる。
        points = sample_line((0, 0), (99_999, 0), 1)
        self.assertEqual(len(points), 100_000)

        # 100,001点必要な場合は生成前に拒否する。
        with self.assertRaises(ValueError):
            sample_line((0, 0), (100_000, 0), 1)

class TestSamplePolyline(unittest.TestCase):

    def test_empty_vertices(self):
        # 空の頂点リストは拒否する。
        with self.assertRaises(ValueError):
            sample_polyline([], 1)

    def test_single_vertex(self):
        # 1頂点の場合は、その点だけを返す。
        self.assertEqual(
            sample_polyline([(2, 3)], 1),
            [(2, 3)],
        )

    def test_two_vertices(self):
        # 2頂点の場合は、直線生成と同じ結果になる。
        self.assertEqual(
            sample_polyline([(0, 0), (9, 0)], 3),
            sample_line((0, 0), (9, 0), 3),
        )

    def test_shared_vertex_not_duplicated(self):
        # 隣接する線分の接続点は1回だけ出力する。
        self.assertEqual(
            sample_polyline(
                [(0, 0), (3, 0), (3, 3)],
                1,
            ),
            [
                (0, 0),
                (1, 0),
                (2, 0),
                (3, 0),
                (3, 1),
                (3, 2),
                (3, 3),
            ],
        )

    def test_total_point_limit(self):
        # 折れ線全体の点数が上限を超える場合は拒否する。
        with self.assertRaises(ValueError):
            sample_polyline(
                [(0, 0), (3, 0), (3, 3)],
                1,
                max_points=6,
            )

if __name__ == "__main__":
    unittest.main()
