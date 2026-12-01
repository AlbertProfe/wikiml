class Track:
    def __init__(self, title, seconds):
        self.title = title
        self.seconds = seconds

    def __str__(self):
        return f"{self.title} ({self.seconds}s)"

    def __gt__(self, another):
        return self.seconds > another.seconds

class Playlist:
    def __init__(self):
        self._tracks = []

    def add(self, track):
        self._tracks.append(track)

    def __iter__(self):
        self._n = 0
        return self

    def __next__(self):
        if self._n < len(self._tracks):
            track = self._tracks[self._n]
            self._n += 1
            return track
        raise StopIteration

a = Track("River", 210)
b = Track("Spark", 185)
print(a > b)
print(b > a)

mix = Playlist()
mix.add(a)
mix.add(b)
for track in mix:
    print(track)
