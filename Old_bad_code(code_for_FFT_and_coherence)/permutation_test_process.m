clear


%Cxy_pre/post_all{no,photo/video}{1,band}{cha,chb}(1,epoch)

%there's no 5,6,8
no_range = [1,2,3,4,7,9,10,11,12,13,14,15]

band = 1
bandname = ["delta","theta","alpha","beta","gamma"] 

load('FFT_Coh_result_pre.mat')
%load('FFT_Coh_result_EC.mat')
%load('permutationTest')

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
p_thers = 0.05 %0.01 %/(32*32)
total_epoch =40

for band = 1:5
    for cha = 1:channel
        for chb = 1:channel

            signal1 = zeros(1,no_range(1,length(no_range)))
            signal2 = zeros(1,no_range(1,length(no_range)))
            
            %get average coherence
            for no = no_range
                for i = 1:total_epoch
                    signal1(1,no) = signal1(1,no) + Cxy_pre_all{no,cond}{1,band}{cha,chb}(1,i)
                    signal2(1,no) = signal2(1,no) + Cxy_post_all{no,cond}{1,band}{cha,chb}(1,i)
                end        
            end
            
            for no = no_range
                signal1(1,no) = signal1(1,no)/total_epoch
                signal2(1,no) = signal2(1,no)/total_epoch
            end

            [p, observeddifference, effectsize] = permutationTest(double(signal2), double(signal1), 1000)
            %[p,h,stats] = signrank(double(signal2), double(signal1),'tail','both','method','approximate');
                
            per_test_p(band,cha,chb) = p

            if p < p_thers
                per_test(band,cha,chb) = effectsize
            else 
                per_test(band,cha,chb) = 0 
            end
 
        end
    end
end

tstats_lim = 1

for band = [3,5]
    
    imagesc(squeeze(per_test(band,:,:)),[-tstats_lim tstats_lim])
    colorbar
    colormap("jet")
    xticks(1:32);
    yticks(1:32);
    xticklabels({'Fp1';'Fz';'F3';'F7';'FT9';'FC5';'FC1';'C3';'T7';'TP9';'CP5';'CP1';'Pz';'P3';'P7';'O1';'Oz';'O2';'P4';'P8';'TP10';'CP6';'CP2';'Cz';'C4';'T8';'FT10';'FC6';'FC2';'F4';'F8';'FP2'});
    yticklabels({'Fp1';'Fz';'F3';'F7';'FT9';'FC5';'FC1';'C3';'T7';'TP9';'CP5';'CP1';'Pz';'P3';'P7';'O1';'Oz';'O2';'P4';'P8';'TP10';'CP6';'CP2';'Cz';'C4';'T8';'FT10';'FC6';'FC2';'F4';'F8';'FP2'});
    xlabel('Channel a ');
    ylabel('Channel b');
    c = colorbar('Ticks',-tstats_lim:1:tstats_lim);
    c.Label.String = ['Coherence tstats ' cond_name ' ' convertStringsToChars(bandname(band))];
    
    saveas(gcf,['D:\Users\user\Downloads\lab data\ppt_result\coherenece_pic\Coherence_permtest_tstsats_' cond_name '_' convertStringsToChars(bandname(band))],'png');

end 

save(['Per_test_' cond_name],'per_test','per_test_p');