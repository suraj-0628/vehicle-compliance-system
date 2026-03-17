from sort import Sort


class TrackerSystem:

    def __init__(self):

        # SORT tracker parameters
        self.tracker = Sort(
            max_age=20,
            min_hits=3,
            iou_threshold=0.3
        )

    def update(self, detections):

        """
        detections format:
        [[x1,y1,x2,y2,score], ...]
        """

        tracks = self.tracker.update(detections)

        return tracks
