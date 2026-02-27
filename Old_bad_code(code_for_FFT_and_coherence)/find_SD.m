clear

%find standard deviation for 12 people


%Cxy_pre/post_all{no,photo/video}{1,band}{cha,chb}(1,epoch)

%there's no 5,6,8
no_range = [1,2,3,4,7,9,10,11,12,13,14,15]

band = 1
bandname = ["delta","theta","alpha","beta","gamma"] 

load('FFT_Coh_result_pre.mat')
%load('FFT_Coh_result_EC.mat')

%photo compare pre/post
%cond = 1
%cond_name = 'Photo'

%Video compare pre/post
cond = 2
cond_name = 'Video'

%EC compare pre/post
%cond = 1
%cond_name = 'EC'


%channel number & p value thershold(preset 0.05)
channel = 32
total_epoch =40
total_no =12

for band = 1:5
    for cha = 1:channel
        for chb = 1:channel

            signal1 = zeros(1,total_epoch)
            signal2 = zeros(1,total_epoch)
            
            %get sd for each time sequence
            
            for i = 1:total_epoch

                avg_pre = 0
                avg_post = 0

                for no = no_range
                    signal1(1,i) = signal1(1,i) + Cxy_pre_all{no,cond}{1,band}{cha,chb}(1,i)^2
                    signal2(1,i) = signal2(1,i) + Cxy_post_all{no,cond}{1,band}{cha,chb}(1,i)^2

                    avg_pre = avg_pre + Cxy_pre_all{no,cond}{1,band}{cha,chb}(1,i)
                    avg_post = avg_post + Cxy_post_all{no,cond}{1,band}{cha,chb}(1,i)

                end  
                   
                avg_pre = avg_pre/total_no
                avg_post = avg_post/total_no
                
                %SD squared
                signal1(1,i) = signal1(1,i)/total_no-avg_pre^2
                signal2(1,i) = signal2(1,i)/total_no-avg_post^2

            end
            
            pre_total(band,cha,chb) = 0 
            post_total(band,cha,chb) = 0 

            for i = 1:total_epoch
                pre_total(band,cha,chb) = pre_total(band,cha,chb) + signal1(1,i)
                post_total(band,cha,chb) = post_total(band,cha,chb) + signal2(1,i)
            end

            pre_total(band,cha,chb) = sqrt(pre_total(band,cha,chb)/total_epoch)
            post_total(band,cha,chb) = sqrt(post_total(band,cha,chb)/total_epoch)
 
        end
    end
end

SD_lim = 0.5

%pre 
for band = [3,5]
    
    imagesc(squeeze(pre_total(band,:,:)),[0 SD_lim])
    colorbar
    colormap("jet")
    xticks(1:32);
    yticks(1:32);
    xticklabels({'Fp1';'Fz';'F3';'F7';'FT9';'FC5';'FC1';'C3';'T7';'TP9';'CP5';'CP1';'Pz';'P3';'P7';'O1';'Oz';'O2';'P4';'P8';'TP10';'CP6';'CP2';'Cz';'C4';'T8';'FT10';'FC6';'FC2';'F4';'F8';'FP2'});
    yticklabels({'Fp1';'Fz';'F3';'F7';'FT9';'FC5';'FC1';'C3';'T7';'TP9';'CP5';'CP1';'Pz';'P3';'P7';'O1';'Oz';'O2';'P4';'P8';'TP10';'CP6';'CP2';'Cz';'C4';'T8';'FT10';'FC6';'FC2';'F4';'F8';'FP2'});
    xlabel('Channel a ');
    ylabel('Channel b');
    c = colorbar('Ticks',0:SD_lim);
    c.Label.String = ['Coherence tstats pre ' cond_name ' ' convertStringsToChars(bandname(band))];
    
    saveas(gcf,['D:\Users\user\Downloads\lab data\ppt_result\coherenece_pic\Coherence_SD_pre_' cond_name '_' convertStringsToChars(bandname(band))],'png');

end 


%post
for band = [3,5]
    
    imagesc(squeeze(post_total(band,:,:)),[0 SD_lim])
    colorbar
    colormap("jet")
    xticks(1:32);
    yticks(1:32);
    xticklabels({'Fp1';'Fz';'F3';'F7';'FT9';'FC5';'FC1';'C3';'T7';'TP9';'CP5';'CP1';'Pz';'P3';'P7';'O1';'Oz';'O2';'P4';'P8';'TP10';'CP6';'CP2';'Cz';'C4';'T8';'FT10';'FC6';'FC2';'F4';'F8';'FP2'});
    yticklabels({'Fp1';'Fz';'F3';'F7';'FT9';'FC5';'FC1';'C3';'T7';'TP9';'CP5';'CP1';'Pz';'P3';'P7';'O1';'Oz';'O2';'P4';'P8';'TP10';'CP6';'CP2';'Cz';'C4';'T8';'FT10';'FC6';'FC2';'F4';'F8';'FP2'});
    xlabel('Channel a ');
    ylabel('Channel b');
    c = colorbar('Ticks',0:SD_lim);
    c.Label.String = ['Coherence tstats post '  ' ' convertStringsToChars(bandname(band))];
    
    saveas(gcf,['D:\Users\user\Downloads\lab data\ppt_result\coherenece_pic\Coherence_SD_post_' cond_name '_' convertStringsToChars(bandname(band))],'png');

end 

save(['Coh_SD_' cond_name],'pre_total','post_total');