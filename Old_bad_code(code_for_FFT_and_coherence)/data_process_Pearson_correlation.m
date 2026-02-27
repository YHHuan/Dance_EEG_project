clear

load('FFT_Coh_result.mat')

%there's no 5,6,8
no_range = [1,2,3,4,7,9,10,11,12,13,14,15]

%see alpha band 8~16
%see gamma band 30~50
frange = 8:16
bandname = 'alpha' 

%photo compare pre/post
cond = 2
cond_name = 'Video'

for cha = 1:32
    for chb = 1:32
        for no = no_range
    
            signal1 = transpose(Cxy_pre_all{cond,no}{cha,chb}(1,frange))
            signal2 = transpose(Cxy_post_all{cond,no}{cha,chb}(1,frange))
                        
            [R,P] = corrcoef(signal1,signal2)

            if no == 1 
                
                if cha ~= chb
                    R_(cha,chb) = R(1,2)
                    P_(cha,chb) = log(P(1,2))/log(10)
                else
                    R_(cha,chb) = 1
                    p_(cha,chb) = 1
                end
            else
                if cha ~= chb
                    R_(cha,chb) = R_(cha,chb) + R(1,2)
                    P_(cha,chb) = P_(cha,chb) + log(P(1,2))/log(10)
                else
                    R_(cha,chb) = 1
                    P_(cha,chb) = 1
                end
            end

        end

        R_(cha,chb) = R_(cha,chb)/length(no_range)
        P_(cha,chb) = P_(cha,chb)/length(no_range)

    end
end

%plot
%tiledlayout(2,2)
%ax11 = nexttile
%title(ax11, [cond_name '_' bandname '_h_'])

imagesc(R_)
colorbar
xticks(1:32);
yticks(1:32);
xticklabels({'Fp1';'Fz';'F3';'F7';'FT9';'FC5';'FC1';'C3';'T7';'TP9';'CP5';'CP1';'Pz';'P3';'P7';'O1';'Oz';'O2';'P4';'P8';'TP10';'CP6';'CP2';'Cz';'C4';'T8';'FT10';'FC6';'FC2';'F4';'F8';'FP2'});
yticklabels({'Fp1';'Fz';'F3';'F7';'FT9';'FC5';'FC1';'C3';'T7';'TP9';'CP5';'CP1';'Pz';'P3';'P7';'O1';'Oz';'O2';'P4';'P8';'TP10';'CP6';'CP2';'Cz';'C4';'T8';'FT10';'FC6';'FC2';'F4';'F8';'FP2'});
xlabel('Channel a ');
ylabel('Channel b');
c = colorbar('Ticks',-1:0.2:1);
c.Label.String = 'Coherence correlation R';

saveas(gcf,['D:\Users\user\Downloads\lab data\ppt_result\coherenece_pic\Coherence_Corrcoef_R_' cond_name '_' bandname],'png');


%log processed
imagesc(P_)
colorbar
xticks(1:32);
yticks(1:32);
xticklabels({'Fp1';'Fz';'F3';'F7';'FT9';'FC5';'FC1';'C3';'T7';'TP9';'CP5';'CP1';'Pz';'P3';'P7';'O1';'Oz';'O2';'P4';'P8';'TP10';'CP6';'CP2';'Cz';'C4';'T8';'FT10';'FC6';'FC2';'F4';'F8';'FP2'});
yticklabels({'Fp1';'Fz';'F3';'F7';'FT9';'FC5';'FC1';'C3';'T7';'TP9';'CP5';'CP1';'Pz';'P3';'P7';'O1';'Oz';'O2';'P4';'P8';'TP10';'CP6';'CP2';'Cz';'C4';'T8';'FT10';'FC6';'FC2';'F4';'F8';'FP2'});
xlabel('Channel a ');
ylabel('Channel b');
c = colorbar('Ticks',-10:0.5:0);
c.Label.String = 'Coherence correlation p (log10)';

saveas(gcf,['D:\Users\user\Downloads\lab data\ppt_result\coherenece_pic\Coherence_Corrcoef_P_' cond_name '_' bandname],'png');
