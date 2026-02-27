%clear workspace
clear

cd 'D:\Users\user\Downloads\lab data\STFT\code_for_FFT_and_coherence'
EEGpath = 'D:\Users\user\Downloads\lab data\STFT\data_for_Coherence\data_S1_[02]_pre';
EEGdataname = 'Photo_S001_20210909'
EEGdatapath = [EEGpath '\' EEGdataname];

EEG = pop_loadset('filename',[EEGdataname '.set'],'filepath',EEGpath);
EEG = eeg_checkset( EEG );



FFT_result = fft(EEG.data(1,:,1)) %get fft

Fs = 500;            % Sampling frequency                           
L = 500*2;             % Length of signal (epoch to epoch seperated)
epoch = length(EEG.epoch) % epoch =40

P2 = abs(FFT_result/L); %look at channel 1 epoch 1
P1 = P2(1:L/2+1);
P1(2:end-1) = 2*P1(2:end-1);

f = Fs*(0:(L/2))/L;

f = f(1,1:101)
P1 = P1(1,1:101)


plot(f,P1) 
title('Single-Sided Amplitude Spectrum of EEG(t)')
xlabel('f (Hz)')
ylabel('|FFT(f)|')

x = EEG.data(1,:,1)
y = EEG.data(2,:,1)
     
fs =5e2;
nfft=64;
noverlap=round(nfft*0.5);

[cxy,fc] = mscohere(x,y,hamming(nfft),noverlap,3:12,fs)

Cxy_pre{2,1} = cxy


plot(fc,cxy)
%fc/pi
