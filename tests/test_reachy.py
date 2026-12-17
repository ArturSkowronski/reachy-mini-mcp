"""Unit tests for reachy.py MCP tools."""

from unittest.mock import MagicMock

import pytest

from reachy import (
    CAMERA_WARMUP_FRAMES,
    capture_image,
    detect_sound_direction,
    express_emotion,
    go_to_sleep,
    look_at_point,
    move_antennas,
    move_head,
    nod,
    play_sound,
    reset_position,
    scan_surroundings,
    shake_head,
    speak_text,
    track_face,
    wake_up,
)


# ---------------------------------------------------------------------------
# wake_up
# ---------------------------------------------------------------------------


async def test_wake_up(mock_reachy):
    """Test that wake_up calls the robot's wake_up method."""
    result = await wake_up()

    assert result == "Reachy woke up!"
    mock_reachy.wake_up.assert_called_once()
    mock_reachy.__enter__.assert_called_once()
    mock_reachy.__exit__.assert_called_once()


# ---------------------------------------------------------------------------
# go_to_sleep
# ---------------------------------------------------------------------------


async def test_go_to_sleep(mock_reachy):
    """Test that go_to_sleep calls goto_sleep."""
    result = await go_to_sleep()

    assert result == "Reachy went to sleep"
    mock_reachy.goto_sleep.assert_called_once()
    mock_reachy.__enter__.assert_called_once()
    mock_reachy.__exit__.assert_called_once()


# ---------------------------------------------------------------------------
# play_sound
# ---------------------------------------------------------------------------


async def test_play_sound(mock_reachy):
    """Test play_sound calls media.play_sound with correct filename."""
    result = await play_sound("dance1")

    assert result == "Reachy played: dance1"
    mock_reachy.media.play_sound.assert_called_once_with("dance1.wav")


async def test_play_sound_appends_wav(mock_reachy):
    """Test that .wav extension is appended to the sound name."""
    await play_sound("confused1")

    mock_reachy.media.play_sound.assert_called_once_with("confused1.wav")


# ---------------------------------------------------------------------------
# look_at_point
# ---------------------------------------------------------------------------


async def test_look_at_point(mock_reachy):
    """Test look_at_point calls look_at_world with correct args."""
    result = await look_at_point(x=1.0, y=0.5, z=0.3, duration=2.0)

    assert result == "Reachy looking at point (1.0, 0.5, 0.3)"
    mock_reachy.look_at_world.assert_called_once_with(1.0, 0.5, 0.3, duration=2.0)


async def test_look_at_point_default_duration(mock_reachy):
    """Test look_at_point uses default duration of 1.0."""
    await look_at_point(x=0.0, y=0.0, z=1.0)

    mock_reachy.look_at_world.assert_called_once_with(0.0, 0.0, 1.0, duration=1.0)


# ---------------------------------------------------------------------------
# reset_position
# ---------------------------------------------------------------------------


async def test_reset_position(mock_reachy, mock_create_head_pose):
    """Test reset_position sends default pose and zeroed antennas."""
    result = await reset_position()

    assert result == "Reachy reset to neutral position"
    mock_create_head_pose.assert_called_once_with()
    mock_reachy.goto_target.assert_called_once_with(
        head=mock_create_head_pose.return_value,
        antennas=[0, 0],
        duration=1.5,
    )


async def test_reset_position_custom_duration(mock_reachy, mock_create_head_pose):
    """Test reset_position respects custom duration."""
    await reset_position(duration=3.0)

    mock_reachy.goto_target.assert_called_once_with(
        head=mock_create_head_pose.return_value,
        antennas=[0, 0],
        duration=3.0,
    )


# ---------------------------------------------------------------------------
# detect_sound_direction
# ---------------------------------------------------------------------------


async def test_detect_sound_direction_with_speech(mock_reachy):
    """Test detect_sound_direction when speech is detected."""
    mock_reachy.media.audio.get_DoA.return_value = (1.57, True)

    result = await detect_sound_direction()

    assert "1.57" in result
    assert "speech detected" in result
    mock_reachy.media.audio.get_DoA.assert_called_once()


async def test_detect_sound_direction_no_speech(mock_reachy):
    """Test detect_sound_direction when no speech is detected."""
    mock_reachy.media.audio.get_DoA.return_value = (0.0, False)

    result = await detect_sound_direction()

    assert "0.00" in result
    assert "no speech detected" in result


async def test_detect_sound_direction_left_side(mock_reachy):
    """Test detect_sound_direction for sound from the left (0 radians)."""
    mock_reachy.media.audio.get_DoA.return_value = (0.0, True)

    result = await detect_sound_direction()

    assert "0.00" in result
    assert "speech detected" in result
    assert "0.0°" in result


# ---------------------------------------------------------------------------
# move_antennas
# ---------------------------------------------------------------------------


async def test_move_antennas_basic(mock_reachy):
    """Test move_antennas with basic values."""
    result = await move_antennas(right=1.0, left=-1.0)

    assert "right=1.00" in result
    assert "left=-1.00" in result
    mock_reachy.goto_target.assert_called_once_with(
        antennas=[1.0, -1.0],
        duration=0.5,
    )


async def test_move_antennas_with_duration(mock_reachy):
    """Test move_antennas with custom duration."""
    result = await move_antennas(right=0.5, left=0.5, duration=1.0)

    assert "right=0.50" in result
    assert "left=0.50" in result
    mock_reachy.goto_target.assert_called_once_with(
        antennas=[0.5, 0.5],
        duration=1.0,
    )


async def test_move_antennas_clamp_upper_bound(mock_reachy):
    """Test that values above 3.14 are clamped."""
    result = await move_antennas(right=5.0, left=4.0)

    assert "right=3.14" in result
    assert "left=3.14" in result
    mock_reachy.goto_target.assert_called_once_with(
        antennas=[3.14, 3.14],
        duration=0.5,
    )


async def test_move_antennas_clamp_lower_bound(mock_reachy):
    """Test that values below -3.14 are clamped."""
    result = await move_antennas(right=-5.0, left=-4.0)

    assert "right=-3.14" in result
    assert "left=-3.14" in result
    mock_reachy.goto_target.assert_called_once_with(
        antennas=[-3.14, -3.14],
        duration=0.5,
    )


async def test_move_antennas_zero_position(mock_reachy):
    """Test move_antennas with zero positions."""
    result = await move_antennas(right=0.0, left=0.0)

    assert "right=0.00" in result
    assert "left=0.00" in result
    mock_reachy.goto_target.assert_called_once_with(
        antennas=[0.0, 0.0],
        duration=0.5,
    )


async def test_move_antennas_exact_boundary(mock_reachy):
    """Test that exact boundary values +-3.14 are not clamped."""
    result = await move_antennas(right=3.14, left=-3.14)

    assert "right=3.14" in result
    assert "left=-3.14" in result
    mock_reachy.goto_target.assert_called_once_with(
        antennas=[3.14, -3.14],
        duration=0.5,
    )


# ---------------------------------------------------------------------------
# move_head
# ---------------------------------------------------------------------------


async def test_move_head_basic(mock_reachy, mock_create_head_pose):
    """Test move_head with all parameters."""
    result = await move_head(
        x=10,
        y=5,
        z=15,
        roll=10,
        pitch=-5,
        yaw=20,
        duration=1.5,
    )

    assert "pos(10, 5, 15)mm" in result
    assert "rot(10, -5, 20)°" in result
    mock_create_head_pose.assert_called_once_with(
        x=10,
        y=5,
        z=15,
        roll=10,
        pitch=-5,
        yaw=20,
        mm=True,
        degrees=True,
    )
    mock_reachy.goto_target.assert_called_once_with(
        head=mock_create_head_pose.return_value,
        duration=1.5,
    )


async def test_move_head_defaults(mock_reachy, mock_create_head_pose):
    """Test move_head with default values."""
    result = await move_head()

    assert "pos(0, 0, 0)mm" in result
    assert "rot(0, 0, 0)°" in result
    mock_create_head_pose.assert_called_once_with(
        x=0,
        y=0,
        z=0,
        roll=0,
        pitch=0,
        yaw=0,
        mm=True,
        degrees=True,
    )
    mock_reachy.goto_target.assert_called_once_with(
        head=mock_create_head_pose.return_value,
        duration=1.0,
    )


async def test_move_head_position_only(mock_reachy, mock_create_head_pose):
    """Test move_head with only position parameters."""
    result = await move_head(x=20, y=10, z=30)

    assert "pos(20, 10, 30)mm" in result
    assert "rot(0, 0, 0)°" in result
    mock_create_head_pose.assert_called_once_with(
        x=20,
        y=10,
        z=30,
        roll=0,
        pitch=0,
        yaw=0,
        mm=True,
        degrees=True,
    )
    mock_reachy.goto_target.assert_called_once_with(
        head=mock_create_head_pose.return_value,
        duration=1.0,
    )


async def test_move_head_rotation_only(mock_reachy, mock_create_head_pose):
    """Test move_head with only rotation parameters."""
    result = await move_head(roll=15, pitch=-10, yaw=30, duration=0.8)

    assert "pos(0, 0, 0)mm" in result
    assert "rot(15, -10, 30)°" in result
    mock_create_head_pose.assert_called_once_with(
        x=0,
        y=0,
        z=0,
        roll=15,
        pitch=-10,
        yaw=30,
        mm=True,
        degrees=True,
    )
    mock_reachy.goto_target.assert_called_once_with(
        head=mock_create_head_pose.return_value,
        duration=0.8,
    )


async def test_move_head_negative_values(mock_reachy, mock_create_head_pose):
    """Test move_head with negative position and rotation values."""
    result = await move_head(x=-10, y=-5, z=-15, roll=-10, pitch=-20, yaw=-30)

    assert "pos(-10, -5, -15)mm" in result
    assert "rot(-10, -20, -30)°" in result
    mock_create_head_pose.assert_called_once_with(
        x=-10,
        y=-5,
        z=-15,
        roll=-10,
        pitch=-20,
        yaw=-30,
        mm=True,
        degrees=True,
    )
    mock_reachy.goto_target.assert_called_once_with(
        head=mock_create_head_pose.return_value,
        duration=1.0,
    )


# ---------------------------------------------------------------------------
# express_emotion
# ---------------------------------------------------------------------------


async def test_express_emotion_happy(mock_reachy, mock_create_head_pose):
    """Test express_emotion with happy emoji."""
    result = await express_emotion("😊")

    assert result == "Reachy expressed: happy (😊)"
    mock_reachy.goto_target.assert_called_once_with(
        head=mock_create_head_pose.return_value,
        antennas=[0.8, 0.8],
        duration=0.8,
    )
    mock_reachy.media.play_sound.assert_called_once_with("dance1.wav")


async def test_express_emotion_confused(mock_reachy, mock_create_head_pose):
    """Test express_emotion with confused emoji."""
    result = await express_emotion("😕")

    assert result == "Reachy expressed: confused (😕)"
    mock_reachy.goto_target.assert_called_once_with(
        head=mock_create_head_pose.return_value,
        antennas=[0.5, -0.3],
        duration=0.6,
    )
    mock_reachy.media.play_sound.assert_called_once_with("confused1.wav")


async def test_express_emotion_impatient(mock_reachy):
    """Test express_emotion with impatient emoji — 3 rapid antenna moves."""
    result = await express_emotion("😤")

    assert result == "Reachy expressed: impatient (😤)"
    assert mock_reachy.goto_target.call_count == 3
    mock_reachy.goto_target.assert_any_call(antennas=[0.7, -0.7], duration=0.2)
    mock_reachy.goto_target.assert_any_call(antennas=[-0.7, 0.7], duration=0.2)
    mock_reachy.media.play_sound.assert_called_once_with("impatient1.wav")


async def test_express_emotion_sleepy(mock_reachy):
    """Test express_emotion with sleepy emoji calls goto_sleep."""
    result = await express_emotion("😴")

    assert result == "Reachy expressed: sleepy (😴)"
    mock_reachy.goto_sleep.assert_called_once()


async def test_express_emotion_wave(mock_reachy):
    """Test express_emotion with wave emoji calls wake_up."""
    result = await express_emotion("👋")

    assert result == "Reachy expressed: greeting (👋)"
    mock_reachy.wake_up.assert_called_once()


async def test_express_emotion_thinking(mock_reachy, mock_create_head_pose):
    """Test express_emotion with thinking emoji."""
    result = await express_emotion("🤔")

    assert result == "Reachy expressed: thinking (🤔)"
    mock_reachy.goto_target.assert_called_once_with(
        head=mock_create_head_pose.return_value,
        antennas=[0.6, -0.6],
        duration=1.0,
    )


async def test_express_emotion_surprised(mock_reachy, mock_create_head_pose):
    """Test express_emotion with surprised emoji."""
    result = await express_emotion("😮")

    assert result == "Reachy expressed: surprised (😮)"
    mock_reachy.goto_target.assert_called_once_with(
        head=mock_create_head_pose.return_value,
        antennas=[1.2, 1.2],
        duration=0.4,
    )


async def test_express_emotion_sad(mock_reachy, mock_create_head_pose):
    """Test express_emotion with sad emoji."""
    result = await express_emotion("😢")

    assert result == "Reachy expressed: sad (😢)"
    mock_reachy.goto_target.assert_called_once_with(
        head=mock_create_head_pose.return_value,
        antennas=[-0.5, -0.5],
        duration=1.2,
    )


async def test_express_emotion_celebrate(mock_reachy, mock_create_head_pose):
    """Test express_emotion with celebrate emoji — wiggle + sound."""
    result = await express_emotion("🎉")

    assert result == "Reachy expressed: celebrate (🎉)"
    assert mock_reachy.goto_target.call_count == 2
    mock_reachy.media.play_sound.assert_called_once_with("dance1.wav")


async def test_express_emotion_neutral(mock_reachy, mock_create_head_pose):
    """Test express_emotion with neutral emoji resets to rest."""
    result = await express_emotion("😐")

    assert result == "Reachy expressed: neutral (😐)"
    mock_reachy.goto_target.assert_called_once_with(
        head=mock_create_head_pose.return_value,
        antennas=[0, 0],
        duration=0.8,
    )


async def test_express_emotion_unsupported(mock_reachy):
    """Test express_emotion with unsupported emoji."""
    result = await express_emotion("🔥")

    assert "Unsupported emoji: 🔥" in result
    assert "Please use one of the supported emojis" in result


@pytest.mark.parametrize("emoji", ["💀", "🤖", "🦄"])
async def test_express_emotion_multiple_unsupported(mock_reachy, emoji):
    """Test that various unsupported emojis all return the error message."""
    result = await express_emotion(emoji)

    assert f"Unsupported emoji: {emoji}" in result


# ---------------------------------------------------------------------------
# speak_text
# ---------------------------------------------------------------------------


async def test_speak_text_plays_audio_and_cleans_temp_file(mock_reachy, tmp_path):
    """Test speak_text generates audio and plays it via Reachy media."""
    from unittest.mock import AsyncMock, patch

    temp_audio = tmp_path / "out.mp3"
    temp_audio.write_bytes(b"not-a-real-audio")

    with (
        patch("reachy.load_elevenlabs_config", return_value=MagicMock()),
        patch(
            "reachy.elevenlabs_tts_to_temp_audio_file",
            new=AsyncMock(return_value=str(temp_audio)),
        ),
    ):
        result = await speak_text("Hello!")

    assert result == "Reachy spoke the provided text via ElevenLabs."
    mock_reachy.media.play_sound.assert_called_once_with(str(temp_audio))
    assert not temp_audio.exists()


# ---------------------------------------------------------------------------
# capture_image
# ---------------------------------------------------------------------------


async def test_capture_image(mock_reachy_with_frame):
    """Test capture_image returns an Image with JPEG data."""
    from mcp.server.fastmcp import Image

    result = await capture_image()

    assert isinstance(result, Image)
    assert mock_reachy_with_frame.media.get_frame.call_count == CAMERA_WARMUP_FRAMES


async def test_capture_image_camera_unavailable(mock_reachy):
    """Test capture_image raises when camera returns None."""
    mock_reachy.media.get_frame.return_value = None

    with pytest.raises(RuntimeError, match="Camera not available"):
        await capture_image()


async def test_capture_image_custom_quality(mock_reachy_with_frame):
    """Test capture_image clamps quality to valid range."""
    from unittest.mock import patch

    with patch("reachy.cv2.imencode", wraps=__import__("cv2").imencode) as mock_enc:
        await capture_image(quality=150)
        # Quality should be clamped to 100
        call_args = mock_enc.call_args
        assert call_args[0][0] == ".jpg"
        quality_param = call_args[0][2]
        assert quality_param[1] == 100


# ---------------------------------------------------------------------------
# scan_surroundings
# ---------------------------------------------------------------------------


async def test_scan_surroundings_default(mock_reachy_with_frame, mock_create_head_pose):
    """Test scan_surroundings captures 5 frames across 120° and returns to center."""
    from mcp.server.fastmcp import Image

    result = await scan_surroundings()

    # 5 text labels + 5 images + 1 summary = 11 items
    assert len(result) == 11
    # Check interleaved text/image pattern
    for i in range(5):
        assert isinstance(result[i * 2], str)
        assert isinstance(result[i * 2 + 1], Image)
    # Summary is last
    assert "Scan complete: 5 positions across 120°" in result[-1]
    # 5 captures + 1 return-to-center = 6 goto_target calls
    assert mock_reachy_with_frame.goto_target.call_count == 6
    assert mock_reachy_with_frame.media.get_frame.call_count == 5


async def test_scan_surroundings_custom_steps(
    mock_reachy_with_frame, mock_create_head_pose
):
    """Test scan_surroundings with 3 steps across 90°."""
    result = await scan_surroundings(steps=3, yaw_range=90.0)

    # 3 text labels + 3 images + 1 summary = 7 items
    assert len(result) == 7
    assert "3 positions across 90°" in result[-1]
    assert "from -45° to +45°" in result[-1]
    # 3 captures + 1 return = 4 goto_target calls
    assert mock_reachy_with_frame.goto_target.call_count == 4


async def test_scan_surroundings_clamps_params(
    mock_reachy_with_frame, mock_create_head_pose
):
    """Test that steps and yaw_range are clamped to valid bounds."""
    result = await scan_surroundings(steps=100, yaw_range=500.0)

    # Steps clamped to 9, yaw_range clamped to 180
    assert "9 positions across 180°" in result[-1]


async def test_scan_surroundings_frame_failure(mock_reachy, mock_create_head_pose):
    """Test scan_surroundings handles frame capture failures gracefully."""
    mock_reachy.media.get_frame.return_value = None

    result = await scan_surroundings(steps=2)

    # 2 failure messages + 1 summary = 3 items (no images)
    assert len(result) == 3
    assert "frame capture failed" in result[0]
    assert "frame capture failed" in result[1]
    assert "Scan complete" in result[2]


async def test_scan_surroundings_yaw_positions(
    mock_reachy_with_frame, mock_create_head_pose
):
    """Test that yaw positions are evenly distributed across the range."""
    await scan_surroundings(steps=3, yaw_range=60.0)

    # Expected yaw positions: -30, 0, +30
    create_calls = mock_create_head_pose.call_args_list
    # First 3 calls are for scan positions, 4th is return-to-center
    yaws = [call.kwargs["yaw"] for call in create_calls[:3]]
    assert yaws == pytest.approx([-30.0, 0.0, 30.0])


# ---------------------------------------------------------------------------
# nod
# ---------------------------------------------------------------------------


async def test_nod_default(mock_reachy, mock_create_head_pose):
    """Test nod with default parameters (2 cycles)."""
    result = await nod()

    assert result == "Reachy nodded (2x)"
    # 2 cycles * 2 moves + 1 return = 5 goto_target calls
    assert mock_reachy.goto_target.call_count == 5


async def test_nod_custom_cycles(mock_reachy, mock_create_head_pose):
    """Test nod with custom cycle count."""
    result = await nod(cycles=3, speed=0.5)

    assert result == "Reachy nodded (3x)"
    # 3 cycles * 2 moves + 1 return = 7 goto_target calls
    assert mock_reachy.goto_target.call_count == 7


async def test_nod_clamps_params(mock_reachy, mock_create_head_pose):
    """Test that nod clamps cycles and speed to valid bounds."""
    result = await nod(cycles=99, speed=5.0)

    assert result == "Reachy nodded (5x)"
    # Clamped to 5 cycles: 5*2 + 1 = 11
    assert mock_reachy.goto_target.call_count == 11


async def test_nod_pitch_values(mock_reachy, mock_create_head_pose):
    """Test that nod uses correct pitch angles."""
    await nod(cycles=1)

    create_calls = mock_create_head_pose.call_args_list
    # First call: pitch down (15), second: pitch up (-10), third: return to neutral
    assert create_calls[0].kwargs["pitch"] == 15
    assert create_calls[1].kwargs["pitch"] == -10


# ---------------------------------------------------------------------------
# shake_head
# ---------------------------------------------------------------------------


async def test_shake_head_default(mock_reachy, mock_create_head_pose):
    """Test shake_head with default parameters (2 cycles)."""
    result = await shake_head()

    assert result == "Reachy shook head (2x)"
    # 2 cycles * 2 moves + 1 return = 5 goto_target calls
    assert mock_reachy.goto_target.call_count == 5


async def test_shake_head_custom_cycles(mock_reachy, mock_create_head_pose):
    """Test shake_head with custom cycle count."""
    result = await shake_head(cycles=1, speed=0.2)

    assert result == "Reachy shook head (1x)"
    # 1 cycle * 2 moves + 1 return = 3 goto_target calls
    assert mock_reachy.goto_target.call_count == 3


async def test_shake_head_clamps_params(mock_reachy, mock_create_head_pose):
    """Test that shake_head clamps cycles and speed to valid bounds."""
    result = await shake_head(cycles=0, speed=0.01)

    # Clamped to 1 cycle, speed to 0.1
    assert result == "Reachy shook head (1x)"
    assert mock_reachy.goto_target.call_count == 3


async def test_shake_head_yaw_values(mock_reachy, mock_create_head_pose):
    """Test that shake_head uses correct yaw angles."""
    await shake_head(cycles=1)

    create_calls = mock_create_head_pose.call_args_list
    # First call: yaw right (-20), second: yaw left (20), third: return to neutral
    assert create_calls[0].kwargs["yaw"] == -20
    assert create_calls[1].kwargs["yaw"] == 20


# ---------------------------------------------------------------------------
# track_face
# ---------------------------------------------------------------------------


async def test_track_face_detects_and_moves(mock_reachy, mock_create_head_pose):
    """Test track_face detects a centered face and moves head toward it."""
    import numpy as np
    from unittest.mock import patch

    fake_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
    mock_reachy.media.get_frame.return_value = fake_frame

    # Coords in downscaled (0.25x) frame — will be scaled back to original
    mock_cascade = MagicMock()
    mock_cascade.detectMultiScale.return_value = np.array([[135, 65, 50, 50]])

    with patch("reachy._get_face_cascade", return_value=mock_cascade):
        result = await track_face()

    assert "Face detected" in result
    assert "moved head" in result
    mock_reachy.goto_target.assert_called_once()


async def test_track_face_no_face(mock_reachy):
    """Test track_face returns message when no face is detected."""
    import numpy as np
    from unittest.mock import patch

    fake_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
    mock_reachy.media.get_frame.return_value = fake_frame

    mock_cascade = MagicMock()
    mock_cascade.detectMultiScale.return_value = np.array([]).reshape(0, 4)

    with patch("reachy._get_face_cascade", return_value=mock_cascade):
        result = await track_face()

    assert result == "No face detected"
    mock_reachy.goto_target.assert_not_called()


async def test_track_face_camera_unavailable(mock_reachy):
    """Test track_face handles missing camera."""
    mock_reachy.media.get_frame.return_value = None

    result = await track_face()

    assert result == "Camera not available"


async def test_track_face_picks_largest(mock_reachy, mock_create_head_pose):
    """Test track_face picks the largest face when multiple are detected."""
    import numpy as np
    from unittest.mock import patch

    fake_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
    mock_reachy.media.get_frame.return_value = fake_frame

    # Two faces in downscaled (0.25x) frame coords
    mock_cascade = MagicMock()
    mock_cascade.detectMultiScale.return_value = np.array(
        [
            [25, 50, 12, 12],  # small face
            [200, 60, 50, 50],  # large face — scales to (800, 240, 200, 200)
        ]
    )

    with patch("reachy._get_face_cascade", return_value=mock_cascade):
        result = await track_face()

    # Should track the large face (center at 900, 340 in original coords)
    assert "900" in result
    assert "340" in result


async def test_track_face_yaw_direction(mock_reachy, mock_create_head_pose):
    """Test that a face on the right produces negative yaw (turn right)."""
    import numpy as np
    from unittest.mock import patch

    fake_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
    mock_reachy.media.get_frame.return_value = fake_frame

    # Face on the right side in downscaled coords (x=225 → original x=900)
    mock_cascade = MagicMock()
    mock_cascade.detectMultiScale.return_value = np.array([[225, 77, 25, 25]])

    with patch("reachy._get_face_cascade", return_value=mock_cascade):
        result = await track_face()

    # Face center at x=950 in original, image center at x=640
    # offset_x positive → yaw negative (turn right)
    assert "yaw=-" in result


# ---------------------------------------------------------------------------
# Connection error tests
# ---------------------------------------------------------------------------


async def test_wake_up_connection_error():
    """Test that connection errors propagate from wake_up."""
    from unittest.mock import MagicMock, patch

    mock_class = MagicMock(side_effect=ConnectionError("Robot not found"))
    with patch("reachy.ReachyMini", mock_class):
        with pytest.raises(ConnectionError, match="Robot not found"):
            await wake_up()


async def test_move_head_connection_error():
    """Test that connection errors propagate from move_head."""
    from unittest.mock import MagicMock, patch

    mock_class = MagicMock(side_effect=ConnectionError("Timeout"))
    with patch("reachy.ReachyMini", mock_class):
        with pytest.raises(ConnectionError, match="Timeout"):
            await move_head()


async def test_detect_sound_connection_error():
    """Test that connection errors propagate from detect_sound_direction."""
    from unittest.mock import MagicMock, patch

    mock_class = MagicMock(side_effect=OSError("Network unreachable"))
    with patch("reachy.ReachyMini", mock_class):
        with pytest.raises(OSError, match="Network unreachable"):
            await detect_sound_direction()


# --- conversation app control via daemon API ---------------------------------

from unittest.mock import AsyncMock  # noqa: E402


class _FakeDaemon:
    def __init__(self, states):
        self.states = list(states)
        self.calls = []

    async def __call__(self, method, path, timeout=30.0):
        self.calls.append((method, path))
        if path == "/api/apps/current-app-status":
            state = self.states.pop(0) if len(self.states) > 1 else self.states[0]
            return None if state is None else {"state": state}
        if path == "/api/motors/status":
            return {"mode": "enabled"}
        return {}


@pytest.mark.asyncio
async def test_start_conversation_wakes_and_starts_app(monkeypatch):
    import reachy

    fake = _FakeDaemon([None, "starting", "running"])
    monkeypatch.setattr(reachy, "_daemon", fake)
    monkeypatch.setattr(reachy.asyncio, "sleep", AsyncMock())
    result = await reachy.start_conversation()
    assert "listening" in result
    posts = [p for m, p in fake.calls if m == "POST"]
    assert posts == [
        "/api/motors/set_mode/enabled",
        "/api/move/play/wake_up",
        "/api/apps/start-app/reachy_mini_conversation_app",
    ]


@pytest.mark.asyncio
async def test_start_conversation_noop_when_running(monkeypatch):
    import reachy

    fake = _FakeDaemon(["running"])
    monkeypatch.setattr(reachy, "_daemon", fake)
    assert "already running" in await reachy.start_conversation()
    assert all(m == "GET" for m, _ in fake.calls)


@pytest.mark.asyncio
async def test_stop_conversation_sleeps_and_disables_motors(monkeypatch):
    import reachy

    fake = _FakeDaemon(["running"])
    monkeypatch.setattr(reachy, "_daemon", fake)
    monkeypatch.setattr(reachy.asyncio, "sleep", AsyncMock())
    assert "asleep" in await reachy.stop_conversation()
    posts = [p for m, p in fake.calls if m == "POST"]
    assert posts == [
        "/api/apps/stop-current-app",
        "/api/move/play/goto_sleep",
        "/api/motors/set_mode/disabled",
    ]
