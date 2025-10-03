document.addEventListener('DOMContentLoaded', function() {
    const appContent = document.getElementById('appContent');
    const enterAppButton = document.getElementById('enterAppButton');
    const getRecommendationsButton = document.getElementById('getRecommendationsButton'); // Get the recommendations button
    const recommendationsDisplay = document.getElementById('recommendationsDisplay'); // Get the display area

    enterAppButton.addEventListener('click', function() {
        document.querySelector('.landing-page').style.display = 'none'; // Target the landing-page class
        appContent.style.display = 'block';
        startApp()
    });

    function startApp() {
        console.log("startApp function called");

        const video = document.getElementById('video');
        const canvas = document.getElementById('canvas');
        const context = canvas.getContext('2d');
        const emotionDisplay = document.getElementById('emotion');
        const audio = document.getElementById('audio');
        const colabUrl = '/emotion'; // Replace with your backend URL
        const emotionImage = document.getElementById('emotionImage');
        const captureButton = document.getElementById('captureButton');


        console.log("captureButton element:", captureButton);

        let lastDetectedEmotion = null;

        // Access webcam
        navigator.mediaDevices.getUserMedia({ video: true })
            .then(stream => {
                video.srcObject = stream;
                video.addEventListener('loadedmetadata', () => {
                    canvas.width = video.videoWidth;
                    canvas.height = video.videoHeight;
                });
            })
            .catch(err => console.error('Error accessing webcam:', err));

        if (captureButton) {
            captureButton.addEventListener('click', function() {
                console.log("Capture button clicked");
                context.drawImage(video, 0, 0, canvas.width, canvas.height);
                const imageData = canvas.toDataURL('image/jpeg');
                console.log("Image captured:", imageData);
                fetch(colabUrl, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ image: imageData })
                })
                .then(response => response.json())
                .then(data => {
                    console.log("Response from backend:", data);
                    if (data.emotion === 'no_face') {
                        emotionDisplay.textContent = 'No Face Detected';
                        emotionImage.src = '/static/noface1.png';
                        lastDetectedEmotion = null;

                    } else if (data.emotion) {
                        emotionDisplay.textContent = 'Emotion: ' + data.emotion;
                        lastDetectedEmotion = data.emotion;
                        updateEmotionImage(data.emotion);
                    } else if (data.error) {
                        emotionDisplay.textContent = 'Error: ' + data.error;
                        emotionImage.src = '';
                        lastDetectedEmotion = null;
                    }
                    // Enable the getRecommendationsButton only when a valid emotion is detected.
                    getRecommendationsButton.disabled = !lastDetectedEmotion;
                })
                .catch(err => {
                    console.error('Error sending image:', err);
                    emotionDisplay.textContent = 'Error sending image.';
                    emotionImage.src = '';
                    lastDetectedEmotion = null;
                    getRecommendationsButton.disabled = true; // Keep the button disabled on error
                });
            });
        } else {
            console.error("captureButton element not found!");
        }

        // Update emotion image based on detected emotion
        function updateEmotionImage(emotion) {
            switch (emotion) {
                case 'happy':
                    emotionImage.src = '/static/happy.png';
                    break;
                case 'sad':
                    emotionImage.src = '/static/sad.png';
                    break;
                case 'angry':
                    emotionImage.src = '/static/angry.png';
                    break;
                case 'neutral':
                    emotionImage.src = '/static/neutral.png';
                    break;
                case 'surprise':
                    emotionImage.src = '/static/surprise.png';
                    break;
                case 'fear':
                    emotionImage.src = '/static/fear.png';
                    break;
                default:
                    emotionImage.src = '/static/default.png';
            }
        }

        // Play music based on detected emotion
        function playMusic(emotion) {
            const musicMap = {
                'happy': ['/static/music/happy1.mp3', '/static/music/happy2.mp3', '/static/music/happy3.mp3', '/static/music/happy4.mp3', '/static/music/happy5.mp3', '/static/music/happy6.mp3', '/static/music/happy7.mp3', '/static/music/happy8.mp3', '/static/music/happy9.mp3'],
                'sad': ['/static/music/sad1.mp3', '/static/music/sad2.mp3','/static/music/sad3.mp3','/static/music/sad4.mp3','/static/music/sad5.mp3','/static/music/sad6.mp3'],
                'angry': ['/static/music/angry1.mp3','/static/music/angry2.mp3','/static/music/angry3.mp3','/static/music/angry4.mp3','/static/music/angry5.mp3','/static/music/angry6.mp3'],
                'neutral': ['/static/music/neutral1.mp3','/static/music/neutral2.mp3','/static/music/neutral3.mp3','/static/music/neutral4.mp3','/static/music/neutral5.mp3','/static/music/neutral6.mp3','/static/music/neutral7.mp3','/static/music/neutral8.mp3'],
                'surprise': ['/static/music/surprise1.mp3', '/static/music/surprise2.mp3', '/static/music/surprise3.mp3', '/static/music/surprise4.mp3', '/static/music/surprise5.mp3', '/static/music/surprise6.mp3'],
                'fear': ['/static/music/fear1.mp3','/static/music/fear2.mp3','/static/music/fear3.mp3','/static/music/fear4.mp3','/static/music/fear5.mp3','/static/music/fear6.mp3'],
                'disgust': ['/static/music/disgust.mp3'],
                
            };

            if (musicMap[emotion]) {
                const musicList = musicMap[emotion];
                const randomIndex = Math.floor(Math.random() * musicList.length);
                const musicPath = musicList[randomIndex];

                fetch(musicPath)
                    .then(response => {
                        if (response.ok) {
                            audio.src = musicPath;
                            audio.play();
                        } else {
                            console.log(`Music file not found: ${musicPath}`);
                        }
                    })
                    .catch(error => {
                        console.error(`Error checking music file: ${musicPath}`, error);
                    });
            }
        }

        // Play music button
        document.getElementById('playMusicButton').addEventListener('click', function() {
            if (lastDetectedEmotion && lastDetectedEmotion !== 'no_face') {
                playMusic(lastDetectedEmotion);
            } else {
                console.log('No valid emotion detected yet.');
            }
        });

        // Get recommendations button functionality
        if (getRecommendationsButton) {
            getRecommendationsButton.addEventListener('click', () => {
                const singerName = document.getElementById('singerName').value;
                const preferredLanguage = document.getElementById('preferredLanguage').value;
                const emotion = emotionDisplay.textContent.split(': ')[1]; // Extract emotion

                recommendationsDisplay.innerHTML = '<p>Loading...</p>'; // Show loading message

                fetch('/recommendations', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ singer: singerName, language: preferredLanguage, emotion: emotion })
                })
                .then(response => response.json())
                .then(data => {
                    recommendationsDisplay.innerHTML = ''; // Clear previous content
                    if (data.youtube_search_url) {
                        const linkElement = document.createElement('a');
                        linkElement.href = data.youtube_search_url;
                        linkElement.textContent = 'GO TO YOUTUBE SEARCH RESULTS';
                        linkElement.target = "_blank"; // Open in a new tab
                        recommendationsDisplay.appendChild(linkElement);
                    } else if (data.error) {
                        recommendationsDisplay.textContent = 'Error: ' + data.error;
                    } else {
                        recommendationsDisplay.textContent = 'No recommendations found.'; // Or any other appropriate message
                    }
                })
                .catch(error => {
                    console.error('Error fetching recommendations:', error);
                    recommendationsDisplay.innerHTML = '<p>Error fetching recommendations.</p>';
                });
            });
           // Disable the button initially, enable it after first emotion detection
           getRecommendationsButton.disabled = true;
        }
    }
});