let time = 1500;
let timer;

function startTimer() {

    timer = setInterval(() => {

        let minutes = Math.floor(time / 60);

        let seconds = time % 60;

        document.getElementById("timer").innerText =
            `${minutes}:${seconds < 10 ? "0" : ""}${seconds}`;

        time--;

        if (time < 0) {

            clearInterval(timer);

            alert("Time's up!");
        }

    }, 1000);
}

function resetTimer() {

    clearInterval(timer);

    time = 1500;

    document.getElementById("timer").innerText =
        "25:00";
}