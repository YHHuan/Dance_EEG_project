%clear workspace
clear

%原始數據有一堆打字錯誤，這裡用的是改好的QAQ
%下次換 S1[2 4]要重新校正，包括甚麼 P001要改, vedio_S010, photo_S002之類的
%photo_S002會有大問題要校正!!

cd 'D:\Users\user\Downloads\lab data\STFT\code_for_FFT_and_coherence'

path_pre = 'D:\Users\user\Downloads\lab data\STFT\data_for_Coherence\data_S1_[02]_pre';
path_post = 'D:\Users\user\Downloads\lab data\STFT\data_for_Coherence\data_S1_[02]_post';
%path_pre = 'D:\Users\user\Downloads\lab data\output\pre_EC_output';
%path_post = 'D:\Users\user\Downloads\lab data\output\post_EC_output';

[EEGdatapath_pre, EEGdataname_pre] = EEGdata_path(path_pre) 
[EEGdatapath_post, EEGdataname_post] = EEGdata_path(path_post);

%EEGdataname = 'Photo_S001_20210909'/

for i = 1:length(EEGdataname_pre)

    name_pre = char(EEGdataname_pre(i));
    name_post = char(EEGdataname_post(i));

    eegdatapath_pre = char(path_pre);
    eegdatapath_post = char(path_post);

    subjectstate = name_post(1:2);
    subjectdate_pre = name_pre(9:16);
    subjectdate_post = name_post(9:16);
    subjectno = name_post(4:7);

    [Cxy_pre, Cxy_post] = coherence_20220522(eegdatapath_pre, eegdatapath_post, name_pre, name_post, subjectstate, subjectno, subjectdate_pre, subjectdate_post);
    
    %Cxy_pre/post_all{no,photo/video}{1,band}{cha,chb}(1,epoch)
    %Cxy_pre/post_all{no,EC}{1,band}{cha,chb}(1,epoch)
    %frequency depends on fr

    %Cxy_pre/post_all{1,15} 1 = EC

    Cxy_pre_all{str2num(subjectno(2:4)),1} = Cxy_pre;
    Cxy_post_all{str2num(subjectno(2:4)),1} = Cxy_post;

end

save('FFT_Coh_result','Cxy_pre_all','Cxy_post_all');