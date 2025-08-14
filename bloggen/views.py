from django.shortcuts import render,redirect
from django.contrib.auth import login, logout,authenticate
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from pytubefix import YouTube
from django.conf import settings
import os
import assemblyai as aai
import re
import openai
from .models import Blogpost 
from urllib.error import HTTPError, URLError
from pytubefix.exceptions import VideoUnavailable,RegexMatchError
from urllib .error import URLError, HTTPError

@login_required
def homescreen(request):
    return render(request, 'bloggen/home.html')


@csrf_exempt
def generate_blog(request):
    
    if request.method == 'POST':

        try:
            data = json.loads(request.body)
            yt_link = data['link']
            print(yt_link)
                        
        except (KeyError, json.JSONDecodeError):
            return JsonResponse({'error':'Invalid Data sent'})
    
    
        #get youtube title
        title= yt_title(yt_link)
        #get transcript
        transcript = get_transcription(yt_link)
        if not transcript:
            return JsonResponse({'error':'error occured.The transcript was not generated'})  
        #use OPENAI to generate blog article
        blog_content = generate_blog_from_transcript(transcript)
        
        if not blog_content:
            return JsonResponse({'error':'Failed to generate blog'})
        
        
        #save response to database
        new_blog_article=Blogpost.objects.create(
            user=request.user,
            youtube_title= title,
            youtube_link =yt_link,
            generate_content= blog_content
        )
        new_blog_article.save()
        
        #return blog article as the response
        return JsonResponse({'content': blog_content})
    else:
        return JsonResponse({'error': 'Invalid request method'})
# def yt_title(link):
#     yt=YouTube(link)
#     title=yt.title
#     return title



def yt_title(yt_link):
    try:
        yt = YouTube(yt_link)
        title = yt.title
        return title
    except HTTPError as e:
        # Handle HTTP errors from the request to YouTube API
        print(f"HTTP error occurred: {e}")
        return "Error: Unable to fetch video title due to HTTP error."
    except URLError as e:
        # Handle URL-related errors (internet connection etc.)
        print(f"URL error occurred: {e}")
        return "Error: Unable to fetch video title due to network issue."
    except Exception as e:
        # Catch other unexpected exceptions
        print(f"An unexpected error occurred: {e}")
        return "Error: Unable to fetch video title due to an unexpected error."

def download_audio(link):
    yt= YouTube(link) 
    
    audio= yt.streams.filter(only_audio=True).first()    
    out_file = audio.download(output_path=settings.MEDIA_ROOT)
    base, ext = os.path.splitext(out_file)
    new_file = base + '.mp3'
    os.rename(out_file, new_file)
    return new_file

def get_transcription(link):
    audio = download_audio(link)
    aai.settings.api_key =os.getenv('aai.settings.api_key')
    
    transcriber= aai.Transcriber()
    transcript = transcriber.transcribe(audio)
    
    return transcript.text

def generate_blog_from_transcript(transcript):
    openai.api_key = os.getenv('openai.api_key')
    
    prompt = f"Based on the following transcript from a YouTube video, write a comprehensive blog article, write it based on the transcript, but dont make it look like a youtube video, make it look like a proper blog article:\n\n{transcript}\n\nArticle:"

    response = openai.completions.create(
        model = "gpt-5",
        prompt=prompt,
        # max_tokens=1000
    )
    
    generated_content=response.choices[0].text.split()
    
    return generated_content

def userlogin(request):
    if request.method == "POST":
        username=request.POST.get("username")
        password=request.POST.get("password")
        
        try:
            #lets check if the user exists
            user= User.objects.get(username=username)
        except:
            messages.error(request, 'The username does not exists')
            
                
        user=authenticate(request,username=username, password=password)
        if user != None:
            login(request, user)
            return redirect('home')
     
        
    return render(request, 'bloggen/login.html')

def userregister(request):
    if request.method == "POST":
        username=request.POST.get("username")
        email=request.POST.get("email")
        password=request.POST.get("password")
        password2=request.POST.get("password2")
        
                    
        if password == password2:                    
            try:
                user=User.objects.create_user(username, email, password)
                user.save()
                login(request, user)
                return redirect('home')
            except:
                messages.error(request, 'error creating account')
        
                              
    return render(request, 'bloggen/register.html')
        
def userlogout(request):
    logout(request)
    return redirect('login')

def bloghistory(request):
    
    return render( request, 'bloggen/bloghistory.html')

def blogdetails(request):
    
    return render( request, 'bloggen/blogdetails.html')