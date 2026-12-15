// Native standalone C++17 example. Linux x86-64 ABI, SDK 4.25.
#include <dlfcn.h>
#include <array>
#include <algorithm>
#include <cmath>
#include <iostream>
#include <iomanip>
#include <stdexcept>
using H=void*;
template<class T>T load(void* l,const char* n){auto p=dlsym(l,n);if(!p)throw std::runtime_error(n);return reinterpret_cast<T>(p);}
int main(int argc,char**argv){
 if(argc!=2){std::cerr<<"usage: pece_demo /path/to/paceval.so\n";return 2;}
 void* l=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL);if(!l){std::cerr<<dlerror()<<'\n';return 1;}
 auto init=load<bool(*)(const char*)>(l,"pacevalLibrary_Initialize");auto create=load<H(*)(const char*,unsigned long,const char*,bool,H)>(l,"pacevalLibrary_CreateComputation");auto err=load<bool(*)(H)>(l,"pacevalLibrary_GetIsError");auto batch=load<bool(*)(H*,unsigned long,double*,unsigned long,double*,double*,double*,int*)>(l,"pacevalLibrary_dGetMultipleComputationsResultsExt");auto del=load<bool(*)(H)>(l,"pacevalLibrary_DeleteComputation");auto freeL=load<bool(*)()>(l,"pacevalLibrary_Free");
 if(!init(nullptr)){dlclose(l);return 1;} std::array<H,4> hs{};int status=0;
 try{
 const char* forms[]={"1/(1+exp(-d*ln(lo/(1-lo))))","1/(1+exp(-d*ln(hi/(1-hi))))","budget-q*p","q*p"};
 for(int i=0;i<4;i++){hs[i]=create(forms[i],6,"d lo hi budget q p",false,nullptr);if(!hs[i]||err(hs[i]))throw std::runtime_error(forms[i]);}
 std::array<double,24> x{0,.75,.9,10000000,900,10450, 4,.75,.9,10000000,1000,10450, 4,.75,.9,10000000,956,10450, -4,.75,.9,10000000,900,10450};
 std::array<double,16> out{};std::array<int,16> errors{};if(batch(hs.data(),4,x.data(),4,out.data(),nullptr,nullptr,errors.data()))throw std::runtime_error("batch");
 const char* expected[]={"INVESTIGATE","REPLAN","EXECUTE","INVESTIGATE"};
 for(int i=0;i<4;i++){
  for(int j=0;j<4;j++)if(errors[j*4+i]||!std::isfinite(out[j*4+i]))throw std::runtime_error("numeric failure");
  double d=x[i*6],a=x[i*6+1],b=x[i*6+2],q=x[i*6+4],p=x[i*6+5];auto prob=[&](double r){return 1/(1+std::exp(-d*std::log(r/(1-r))));};
  if(std::abs(out[i]-prob(a))>1e-10||std::abs(out[4+i]-prob(b))>1e-10||std::abs(out[8+i]-(x[i*6+3]-q*p))>1e-6||std::abs(out[12+i]-q*p)>1e-6)throw std::runtime_error("oracle");
  double lower=std::min(out[i],out[4+i]);std::string decision=out[8+i]<0?"REPLAN":lower<.95?"INVESTIGATE":"EXECUTE";if(decision!=expected[i])throw std::runtime_error("decision");
  std::cout<<std::setprecision(10)<<"case "<<i+1<<" lower="<<lower<<" margin_cents="<<out[8+i]<<" decision="<<decision<<'\n';
 }
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';status=1;}for(auto h:hs)if(h)del(h);freeL();dlclose(l);return status;
}
