// Equivalent ten-kernel fixed-formula comparison. Linux SDK 4.25 dynamic ABI.
#include <dlfcn.h>
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <random>
#include <stdexcept>
#include <vector>
using H=void*;using Clock=std::chrono::steady_clock;
template<class T>T load(void*l,const char*n){auto p=dlsym(l,n);if(!p)throw std::runtime_error(n);return reinterpret_cast<T>(p);}
int main(int argc,char**argv){if(argc!=2)return 2;void*l=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL);if(!l)return 1;
 auto init=load<bool(*)(const char*)>(l,"pacevalLibrary_Initialize");auto create=load<H(*)(const char*,unsigned long,const char*,bool,H)>(l,"pacevalLibrary_CreateComputation");auto err=load<bool(*)(H)>(l,"pacevalLibrary_GetIsError");auto batch=load<bool(*)(H*,unsigned long,double*,unsigned long,double*,double*,double*,int*)>(l,"pacevalLibrary_dGetMultipleComputationsResultsExt");auto del=load<bool(*)(H)>(l,"pacevalLibrary_DeleteComputation");auto freeL=load<bool(*)()>(l,"pacevalLibrary_Free");
 const char* forms[]={"1/(1+exp(-d*ln(lo/(1-lo))-a*ln(19)))","1/(1+exp(-d*ln(hi/(1-hi))-a*ln(19)))","q*pmax","budget-q*pmax","cap-q","q-need","q*value-q*pmax","riskleft-risk","0.05+0.9*prob","prob*benefit-(1-prob)*loss-querycost"};
 std::array<H,10> hs{};if(!init(nullptr))return 1;int status=0;try{for(int j=0;j<10;j++){hs[j]=create(forms[j],16,"d lo hi a q pmax budget cap need value riskleft risk prob benefit loss querycost",false,nullptr);if(!hs[j]||err(hs[j]))throw std::runtime_error(forms[j]);}
 std::mt19937 rng(42);std::cout<<"backend,batch,formulas,repeats,p50_us,p95_us,min_us\n";volatile double sink=0;
 for(int n:{1,16,256,4096}){std::vector<double>x(16*n),out(10*n),ref(10*n);std::vector<int>errors(10*n);for(int i=0;i<n;i++){std::array<double,16>r{double(int(rng()%25)-12),.75,.90,0.,double(300+rng()%1200),10450,1e7,1500,300,13000,100000,12000,.5,100000,500000,1000};std::copy(r.begin(),r.end(),x.begin()+16*i);}
 auto fixed=[&](){for(int i=0;i<n;i++){const double*z=&x[16*i];double d=z[0],lo=z[1],hi=z[2],a=z[3],q=z[4],p=z[5];auto sig=[&](double r){return 1/(1+std::exp(-d*std::log(r/(1-r))-a*std::log(19.)));};std::array<double,10>r{sig(lo),sig(hi),q*p,z[6]-q*p,z[7]-q,q-z[8],q*z[9]-q*p,z[10]-z[11],.05+.9*z[12],z[12]*z[13]-(1-z[12])*z[14]-z[15]};for(int j=0;j<10;j++)ref[j*n+i]=r[j];}};
 auto native=[&](){if(batch(hs.data(),10,x.data(),n,out.data(),nullptr,nullptr,errors.data()))throw std::runtime_error("batch");for(int i=0;i<10*n;i++)if(errors[i]||!std::isfinite(out[i]))throw std::runtime_error("native error");};
 fixed();native();for(int i=0;i<10*n;i++)if(std::abs(out[i]-ref[i])>2e-8+2e-12*std::abs(ref[i]))throw std::runtime_error("oracle");
 for(int method=0;method<2;method++){std::vector<double>v;for(int k=0;k<30;k++){auto t=Clock::now();if(method==0)native();else fixed();auto us=std::chrono::duration<double,std::micro>(Clock::now()-t).count();sink=sink+(method==0?out[k%(10*n)]:ref[k%(10*n)]);v.push_back(us);}std::sort(v.begin(),v.end());std::cout<<(method==0?"paceval_cpp":"fixed_cpp")<<','<<n<<",10,30,"<<std::setprecision(9)<<(v[14]+v[15])/2<<','<<v[28]<<','<<v[0]<<'\n';}
 }(void)sink;
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';status=1;}for(auto h:hs)if(h)del(h);freeL();dlclose(l);return status;}
