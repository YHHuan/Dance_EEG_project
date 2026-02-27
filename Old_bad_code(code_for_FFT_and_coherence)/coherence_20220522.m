
function [Cxy_pre, Cxy_post]=coherence_20220522(eegdatapath_pre, eegdatapath_post, name_pre, name_post, subjectstate, subjectno, subjectdate_pre, subjectdate_post)

EEG_pre = pop_loadset('filename',name_pre ,'filepath',eegdatapath_pre);
EEG_post = pop_loadset('filename',name_post,'filepath',eegdatapath_post);

%frequency range 
%delta 0~4 (fr_freq)
%theta 4~7 (fr_freq 1~2)
%alpha 8~13
%beta 13~30
%gamma 30~50
%list band from delta to gamma
full_range = 1:50
fr_freq  = [1,4,8,13,30,50];
bandname = ["delta","theta","alpha","beta","gamma"] 

% calculate coherence

fs =5e2;
nfft=101;
noverlap=round(nfft*0.5);

for cha = 1:32
    for chb = 1:32
        for epo = 1:40

            fs =5e2;
            nfft=64;
            noverlap=round(nfft*0.5);
    
            x = EEG_pre.data(cha,:,epo)
            y = EEG_pre.data(chb,:,epo)
                
            [Cxy_pr,fc] = mscohere(x,y,hamming(nfft),noverlap,full_range,fs)       
           

            x = EEG_post.data(cha,:,epo)
            y = EEG_post.data(chb,:,epo)
                
            [Cxy_po,fc] = mscohere(x,y,hamming(nfft),noverlap,full_range,fs)

            for band_info = 1:5

                fr = fr_freq(band_info):fr_freq(band_info+1);

                Cxy_pre{1,band_info}{cha,chb}(1,epo) = mean(Cxy_pr(fr))
                Cxy_post{1,band_info}{cha,chb}(1,epo) = mean(Cxy_po(fr))


            end

        end
    end
end

%saveas(gcf,['D:\Users\user\Downloads\lab data\STFT\spectogram_result_pic\' EEGdataname '_channel' num2str(channel) '_3D_surface'],'png');
%close;

return

%get fft(included in mscoherence)

%pre_fft = fft(EEG_pre.data(ch,:,epo)) 
%post_fft = fft(EEG_post.data(ch,:,epo))

%Fs = 500;            % Sampling frequency                           
%L = 500*2;             % Length of signal (epoch to epoch seperated)
%epoch = length(EEG_pre.epoch) % epoch =40

%frequency move in the unit od 0.5
%f = Fs*(0:(L/2))/L;

%Compute the two-sided spectrum P2. Then compute the single-sided spectrum P1 based on P2 and the even-valued signal length L.
%P2 = abs(pre_fft/L); 
%P1 = P2(1:L/2+1);
%P1(2:end-1) = 2*P1(2:end-1);
%pre_fft = P1(1,1:101)

%P2 = abs(post_fft/L); 
%P1 = P2(1:L/2+1);
%P1(2:end-1) = 2*P1(2:end-1);
%post_fft = P1(1,1:101)

%plot(f,P1) 
%title('Single-Sided Amplitude Spectrum of EEG(t)')
%xlabel('f (Hz)')
%ylabel('|FFT(f)|')

%add up epoch

%FFT_pre(ch,:)= FFT_pre(ch,:) + pre_fft(1,:)
%FFT_post(ch,:) = FFT_post(ch,:) + post_fft(1,:)
