document.getElementById('generateblogbutton').addEventListener('click', async() => {
    const youtubelink = document.getElementById('YouTubeLink').value;
    const blogcontent = document.getElementById('blogcontent');


    if(youtubelink){
        document.getElementById('loading-circle').style.display= 'block';

        blogcontent.innerHTML= '';

        const endpointurl = '/generate-blog/';

        try {
            const response = await fetch( endpointurl, {

                method: 'POST',
                headers:{
                    'Content-Type':'application/json',
                },
                body: JSON.stringify({link: youtubelink}),
            });
            const data =await response.json();

            blogcontent.innerHTML= data.content;
        }catch (error){
            console.error("Error Occured:", error);
            alert("Something went wrong. Please try again later");
            
        }
        document.getElementById('loading-circle').style.display = 'none';
        
    }else{
        alert("Please enter a YouTube link");
    }
});