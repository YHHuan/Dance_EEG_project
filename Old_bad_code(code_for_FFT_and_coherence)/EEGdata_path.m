
%抓出我要的資料 會配合pathlist故直接用即可
function [EEGdatapath, EEGdataname] = EEGdata_path(path) 

datalist = pathlist(path) ;

EEGpath ={};%建立一個單元陣列，陣列的每個單元中包含一個目錄

for i = 1:length(datalist)
    pathname = char(datalist(i)) ;
    %disp(pathname);
    EEGpath = [ EEGpath ; pathname ]
    
end

clear pathname datalist;

EEGdatapath = {};
EEGdataname = {};

for i = 1:length(EEGpath)
    pathname = dir([char(EEGpath(i)) '*.set']);
    for j = 1:length(pathname)
        EEGdatapath = [ EEGdatapath ; [char(EEGpath(i)) char(pathname(j).name)]];
        EEGdataname = [ EEGdataname ; char(pathname(j).name)];
    end
end

clear pathname;


        
        
        
