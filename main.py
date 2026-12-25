"""Two independent, relative palm-height controls for Windows."""
import argparse
from time import monotonic


class Motion:
    def __init__(self, level, floor=0):
        self.level = level
        self.floor = floor
        self.reset()

    def reset(self):
        self.anchor = self.y = None
        self.frames = 0
        self.next_change = 0

    def update(self, y, now):
        if y is None:
            self.reset()
            return
        self.y = y if self.y is None else .55*self.y + .45*y
        self.frames += 1
        if self.frames <= 5:
            self.anchor = self.y
            return
        # Image y decreases as a palm moves up. Each 5% of frame height
        # changes the setting by 4 percentage points.
        delta = self.anchor - self.y
        if abs(delta) < .05 or now < self.next_change:
            return
        sign = 1 if delta > 0 else -1
        self.anchor = self.y
        self.next_change = now + .12
        new = min(100, max(self.floor, self.level + 4*sign))
        if new != self.level:
            self.level = new
            return new


def palms(result, swap):
    heights = {}
    for hand, info in zip(result.multi_hand_landmarks or [], result.multi_handedness or []):
        guess = info.classification[0]
        side = guess.label
        if swap:
            side = 'Left' if side == 'Right' else 'Right'
        # Ignore uncertain or duplicate assignments for this frame.
        y = sum(hand.landmark[i].y for i in (0, 5, 9, 13, 17))/5
        heights[side] = None if side in heights or guess.score < .8 else y
    return heights


def connect(side, display):
    if side == 'Right':
        audio = speakers()
        return (round(100*audio.GetMasterVolumeLevelScalar()),
                lambda n: audio.SetMasterVolumeLevelScalar(n/100, None))
    import screen_brightness_control as sbc
    return (int(sbc.get_brightness(display=display)[0]),
            lambda n: sbc.set_brightness(n, display=display))


def speakers():
    from ctypes import POINTER, cast
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    device = AudioUtilities.GetSpeakers()
    interface = device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return cast(interface, POINTER(IAudioEndpointVolume))


class Channel:
    def __init__(self, side, display, live):
        self.side = side
        self.name = side + (' / Volume' if side == 'Right' else ' / Brightness')
        self.live = live
        self.error = False
        try:
            value, self.write = connect(side, display)
        except Exception as error:
            print(self.name, error)
            self.error = True
            value = 50
        self.motion = Motion(value, 10 if side == 'Left' else 0)

    def tick(self, y, now):
        if self.error and self.live:
            return self.name + '   unavailable'
        change = self.motion.update(y, now)
        if self.live and change is not None:
            try:
                self.write(change)
            except Exception as error:
                print(self.name, error)
                self.error = True
                return self.name + '   unavailable'
        state = 'waiting' if y is None else ('hold' if self.motion.frames <= 5 else 'ready')
        return f'{self.name}   {self.motion.level}%   {state}'


def main():
    import cv2
    import mediapipe as mp
    parser = argparse.ArgumentParser()
    parser.add_argument('--camera', type=int, default=0)
    parser.add_argument('--display', type=int, default=0)
    args = parser.parse_args()
    live = swap = False
    channels = []
    window = 'Hand Controls'
    camera = cv2.VideoCapture(args.camera)
    try:
        with mp.solutions.hands.Hands(max_num_hands=2, model_complexity=0,
                min_detection_confidence=.7, min_tracking_confidence=.65) as tracker:
            while True:
                if not channels:
                    channels = [Channel(side, args.display, live) for side in ('Right','Left')]
                ok, frame = camera.read()
                if not ok:
                    raise RuntimeError('Check camera permissions or try Start.bat --camera 1')
                frame = cv2.flip(frame, 1)
                h, w = frame.shape[:2]
                result = tracker.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                ys = palms(result, swap)
                for hand in result.multi_hand_landmarks or []:
                    mp.solutions.drawing_utils.draw_landmarks(
                        frame, hand, mp.solutions.hands.HAND_CONNECTIONS)
                scale = min(.58, w/980)
                def title(line, y, color=(245,245,245)):
                    cv2.putText(frame,line,(12,y),0,scale,color,1,cv2.LINE_AA)
                cv2.rectangle(frame,(0,0),(w,90),(32,24,20),-1)
                title(('LIVE' if live else 'PREVIEW') + ('   /   Swapped' if swap else ''),21)
                for i, ch in enumerate(channels):
                    color = [(150,235,95),(45,205,255)][i]
                    title(ch.tick(ys.get(ch.side),monotonic()),49+i*27,color)
                cv2.rectangle(frame,(0,h-35),(w,h),(32,24,20),-1)
                title('Space: live / preview     S: swap hands     Q: exit',h-12)
                cv2.imshow(window,frame)
                key = cv2.waitKey(1) & 255
                if key in (27,81,113) or cv2.getWindowProperty(window,cv2.WND_PROP_VISIBLE)<1:
                    break
                if key == 32:
                    live = not live
                    channels = []
                elif key in (83,115):
                    swap = not swap
                    live = False
                    channels = []
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
