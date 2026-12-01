from fabric.widgets.box import Box

from utils.camera_notch import CameraNotch


class CameraSplit(Box):
    """Two equally wide sides with the camera's width left empty between them."""

    def __init__(self, camera: CameraNotch, left, right, spacing: int = 8, **kwargs):
        self.left, self.gap, self.right = (
            Box(orientation="h", spacing=spacing, v_align="center", children=left),
            Box(),
            Box(orientation="h", spacing=spacing, v_align="center", children=right),
        )
        self.left.set_size_request(camera.side, -1)
        self.gap.set_size_request(camera.gap, -1)
        self.right.set_size_request(camera.side, -1)
        super().__init__(
            orientation="h",
            h_align="center",
            children=[self.left, self.gap, self.right],
            **kwargs,
        )
        self.add_style_class("camera")
