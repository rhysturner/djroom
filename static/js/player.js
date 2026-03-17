/* djroom audio player */
const audio = document.getElementById('global-audio');
const player = document.getElementById('player');
const playBtn = document.getElementById('player-play');
const seekBar = document.getElementById('player-seek');
const currentTimeEl = document.getElementById('player-current');
const durationEl = document.getElementById('player-duration');
const titleEl = document.getElementById('player-title');
const artistEl = document.getElementById('player-artist');
const coverEl = document.getElementById('player-cover');

let currentTrackPk = null;

function formatTime(s) {
    if (!isFinite(s) || isNaN(s)) return '0:00';
    const m = Math.floor(s / 60);
    const sec = Math.floor(s % 60);
    return `${m}:${sec.toString().padStart(2, '0')}`;
}

function playTrack(pk, url, title, artist, cover, streamUrl) {
    if (currentTrackPk === pk && !audio.paused) {
        audio.pause();
        playBtn.textContent = '▶';
        return;
    }
    if (currentTrackPk !== pk) {
        audio.src = url;
        titleEl.textContent = title;
        artistEl.textContent = artist;
        coverEl.src = cover || '';
        coverEl.style.display = cover ? 'block' : 'none';
        currentTrackPk = pk;
        // Record stream
        if (streamUrl) {
            fetch(streamUrl, {method: 'GET'}).catch(() => {});
        }
    }
    audio.play();
    playBtn.textContent = '⏸';
    player.classList.remove('hidden');
}

function togglePlay() {
    if (audio.paused) {
        audio.play();
        playBtn.textContent = '⏸';
    } else {
        audio.pause();
        playBtn.textContent = '▶';
    }
}

function seek(value) {
    if (audio.duration) {
        audio.currentTime = (value / 100) * audio.duration;
    }
}

function setVolume(value) {
    audio.volume = value;
}

audio.addEventListener('timeupdate', () => {
    if (audio.duration) {
        seekBar.value = (audio.currentTime / audio.duration) * 100;
        currentTimeEl.textContent = formatTime(audio.currentTime);
    }
});

audio.addEventListener('loadedmetadata', () => {
    durationEl.textContent = formatTime(audio.duration);
});

audio.addEventListener('ended', () => {
    playBtn.textContent = '▶';
});
