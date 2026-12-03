class Playlist:
    def __init__(self, name):
        self.name = name
        self.songs = []

    def add(self, song):
        self.songs.append(song)

    def remove(self, song):
        if song in self.songs:
            self.songs.remove(song)

    def count(self):
        return len(self.songs)

    def show(self):
        lines = []
        for number, song in enumerate(self.songs, start=1):
            lines.append(f"{number}. {song}")
        return "\n".join(lines)


def main():
    playlist = Playlist("Road trip")
    playlist.add("Kun Faya Kun")
    playlist.add("Yellow")
    playlist.add("Vande Mataram")
    playlist.remove("Yellow")
    playlist.remove("Not in the list")
    print(playlist.name, "has", playlist.count(), "songs")
    print(playlist.show())


main()
