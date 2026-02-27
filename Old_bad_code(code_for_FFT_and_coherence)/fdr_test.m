import fdr_bh.m.*

for j = 1:32
    for i = 1:32
        p_avg_10(1,i,j) = 10^p_avg(1,i,j);
    end
end

[h, crit_p, adj_ci_cvrg, adj_p]=fdr_bh(p_avg_10(1,:,:),0.05,'pdep','No');

%imagesc(squeeze(h(1,:,:)))
imagesc(squeeze(adj_p(1,:,:)))

