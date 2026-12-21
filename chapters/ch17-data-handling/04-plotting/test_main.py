import matplotlib.pyplot as plt
from main import bar_chart, histogram, line_chart


def test_charts_are_saved_with_labels(tmp_path):
    for make in (line_chart, bar_chart, histogram):
        path = tmp_path / f"{make.__name__}.png"
        fig = make(path)
        assert path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
        assert fig.axes[0].get_title()
        plt.close(fig)


def test_line_chart_data(tmp_path):
    fig = line_chart(tmp_path / "x.png")
    ys = fig.axes[0].lines[0].get_ydata()
    assert max(ys) == 342 and len(ys) == 12
    plt.close(fig)
