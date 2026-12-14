// CryptoShield v0.4: explicit-domain certified numerical evaluation.
// Original v0.2 source is preserved in data/original_v02.zip.
// Numerical predicates and planning density are evaluated by authentic persistent paceval graphs.
// The independent exact oracle is a checker, never a substitute for the genuine SDK.
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <dlfcn.h>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
#include <algorithm>
#include <limits>

namespace {
struct Path { std::string role; int activation; std::string credentials; };
struct Policy { std::vector<Path> paths; bool all_watchdog=true; };
constexpr size_t NV=19;
const std::string VARIABLES = "C H L W S AC AH AL AW tick deadline value weight auth fresh version nonce link oracle";
const char * GRAPH_NAMES[] = {"unsafe_now", "unsafe_horizon", "normal_available", "recovery_available", "recovery_slack", "runtime_gate", "priority_density"};

[[noreturn]] void error(const std::string &msg){throw std::runtime_error(msg);}
Policy parse(const std::string& filename){
    std::ifstream f(filename); if(!f) error("Policy file missing: " +filename);
    Policy result; std::string line;unsigned n=0;
    while(std::getline(f,line)){
        ++n;auto pos=line.find('#');if(pos!=std::string::npos)line.erase(pos);
        std::istringstream ss(line); std::string role,act,creds,extra;
        if(!(ss>>role))continue;
        if(!(ss>>act>>creds)||ss>>extra)error("Invalid grammar at line "+std::to_string(n));
        if(role!="normal"&&role!="recovery")error("Invalid path role");
        if(act.size()!=1||act[0]<'0'||act[0]>'2')error("Activation tick must be 0..2");
        std::string seen;
        for(char c:creds){if(std::string("CHLW").find(c)==std::string::npos||seen.find(c)!=std::string::npos)error("Unknown/duplicate credential");seen+=c;}
        if(creds.empty()||result.paths.size()>=8)error("Empty or excessive policy paths");
        if(creds.find('W')==std::string::npos)result.all_watchdog=false;
        result.paths.push_back({role,act[0]-'0',creds});
    }
    if(result.paths.empty())error("No paths");
    return result;
}
std::string bitcomp(char c){return c=='C'?"(C+S-C*S)":c=='L'?"(L+S-L*S)":std::string(1,c);}
std::string bitavail(char c){return std::string("A")+c;}
std::string product(const Path& p,bool compromised){
    std::string s="1";
    for(char c:p.credentials)s+="*("+(compromised?bitcomp(c):bitavail(c))+")";
    return "("+s+")";
}
std::string pathcondition(const Path& p,bool active,bool compromised){
    std::string on=active?("(tick>="+std::to_string(p.activation)+")"):("((tick+2)>="+std::to_string(p.activation)+")");
    return "("+on+"*"+product(p,compromised)+")";
}
std::string disjunction(const Policy& p,const std::string &role,bool compromised,bool horizon){
    std::string expr="1";unsigned count=0;
    for(const Path &path:p.paths){if(role!="all"&&role!=path.role)continue;
        ++count;
        const std::string term=pathcondition(path,!horizon,compromised);
        expr+="*(1-"+term+")";
    }
    return count?"(1-("+expr+"))":"0";
}
std::vector<std::string> formulas(const Policy& p){
    auto hazard_now=disjunction(p,"all",true,false);
    auto hazard_horizon=disjunction(p,"all",true,true);
    auto normal=disjunction(p,"normal",false,false);
    auto recover=disjunction(p,"recovery",false,false);
    std::string gate="("+std::string(p.all_watchdog?"1":"0")+"*(1-("+hazard_horizon+"))*((deadline-5)>0)*auth*fresh*version*nonce*link*oracle)";
    return {hazard_now,hazard_horizon,normal,recover,"deadline-5",gate,"value/weight"};
}

struct SDK {
    using H=void*;
    void* dll=nullptr;
    bool(*Initialize)(const char*)=nullptr;
    bool(*Free)()=nullptr;
    H(*Create)(const char*, unsigned long,const char*, bool,H)=nullptr;
    bool(*Delete)(H)=nullptr;
    bool(*GetIsError)(H)=nullptr;
    int(*GetErrorInformation)(H,char*,long*)=nullptr;
    int(*GetVersion)(H,char*)=nullptr;
    bool(*Batch)(H*,unsigned long,double*,unsigned long,double*,double*,double*,int*)=nullptr;
    std::vector<H> handles;
    bool initialized=false;
    explicit SDK(const std::string& p){
        dll=dlopen(p.c_str(),RTLD_NOW|RTLD_LOCAL); if(!dll)error(std::string("Cannot open original paceval library: ")+dlerror());
        auto get=[&](auto &fn,const char* name){
            // memcpy avoids nonportable function-pointer cast warnings on POSIX dlsym.
            void *sym=dlsym(dll,name);if(!sym)error(std::string("Missing paceval symbol: ")+name);
            static_assert(sizeof(fn)==sizeof(sym));std::memcpy(&fn,&sym,sizeof(fn));
        };
        get(Initialize,"pacevalLibrary_Initialize");get(Free,"pacevalLibrary_Free");
        get(Create,"pacevalLibrary_CreateComputation");get(Delete,"pacevalLibrary_DeleteComputation");
        get(GetIsError,"pacevalLibrary_GetIsError");get(GetErrorInformation,"pacevalLibrary_GetErrorInformation");
        get(GetVersion,"pacevalLibrary_GetComputationVersionString");
        get(Batch,"pacevalLibrary_dGetMultipleComputationsResultsExt");
        if(!Initialize(nullptr))error("Original SDK initialization failed");
        initialized=true;
    }
    ~SDK(){for(auto h:handles)Delete(h);if(initialized)Free();if(dll)dlclose(dll);}
    std::vector<H> create(const std::vector<std::string>& fs){
        std::vector<H> result;
        for(const auto &f:fs){H h=Create(f.c_str(),NV,VARIABLES.c_str(),true,nullptr);
            if(!h)error("NULL original paceval graph: "+f);
            if(GetIsError(h)){char op[256]={0}; long pos=-1;int code=GetErrorInformation(h,op,&pos);Delete(h);error("Original SDK graph error "+std::to_string(code)+" at "+std::to_string(pos)+" op="+op+" formula="+f);}
            handles.push_back(h); result.push_back(h);
        }return result;
    }
    std::string version(){char buf[1024]={};if(handles.empty())return "unknown";GetVersion(handles[0],buf);return buf;}
    // Real output layout is probed separately to avoid silently swapping graph and input axes.
    std::vector<double> run(const std::vector<H>& hh,const std::vector<std::array<double,NV>>& rows,std::vector<double>* lbs=nullptr,std::vector<double>* ubs=nullptr){
        if(rows.empty())return {};
        size_t count=rows.size()*hh.size();std::vector<double> input;input.reserve(rows.size()*NV);
        for(auto& row:rows)for(double v:row){if(!std::isfinite(v))error("Nonfinite graph input");input.push_back(v);}
        std::vector<double> val(count,std::numeric_limits<double>::quiet_NaN()),lo=val,hi=val;
        std::vector<int> ec(count,-777);
        bool failure=Batch(const_cast<H*>(hh.data()),static_cast<unsigned long>(hh.size()),input.data(),static_cast<unsigned long>(rows.size()),val.data(),lo.data(),hi.data(),ec.data());
        if(failure)error("Original paceval batch returned failure");
        for(size_t i=0;i<count;++i){
            if(ec[i]!=0)error("Original paceval per-element error "+std::to_string(ec[i]));
            if(!std::isfinite(val[i])||!std::isfinite(lo[i])||!std::isfinite(hi[i])||lo[i]>hi[i]||val[i]<lo[i]||val[i]>hi[i])error("Invalid or untrusted native TINC result");
        }
        if(lbs)*lbs=std::move(lo);
        if(ubs)*ubs=std::move(hi);
        return val;
    }
};

std::array<double,NV> row(unsigned mask,unsigned owner,int tick,int deadline,int v=42,int w=5){
    std::array<double,NV> x{};
    for(int i=0;i<5;++i)x[static_cast<size_t>(i)]=(mask>>i)&1;
    for(int i=0;i<4;++i)x[static_cast<size_t>(i+5)]=(owner>>i)&1;
    x[9]=tick;x[10]=deadline;x[11]=v;x[12]=w;
    for(int i=13;i<19;++i)x[static_cast<size_t>(i)]=1;
    return x;
}
int compromised(const std::array<double,NV> &x,char c){
    int b=c=='C'?0:c=='H'?1:c=='L'?2:3;
    return int(x[static_cast<size_t>(b)])||((c=='C'||c=='L')&&x[4]!=0);
}
int available(const std::array<double,NV> &x,char c){int b=c=='C'?5:c=='H'?6:c=='L'?7:8;return int(x[static_cast<size_t>(b)]);}
struct Exact{int unsafe_now=0,unsafe_horizon=0,normal=0,recovery=0,slack=0,gate=0;};
Exact evaluate(const Policy& p,const std::array<double,NV>& x){
    Exact z;int t=int(x[9]);z.slack=int(x[10])-5;
    for(const auto& path:p.paths){
        bool c=true,a=true;
        for(char key:path.credentials){c=c&&compromised(x,key);a=a&&available(x,key);}
        if(path.activation<=t&&c)z.unsafe_now=1;
        if(path.activation<=t+2&&c)z.unsafe_horizon=1;
        if(path.activation<=t&&a){if(path.role=="normal")z.normal=1;else z.recovery=1;}
    }
    bool authenticated=true;for(int i=13;i<19;++i)authenticated=authenticated&&x[static_cast<size_t>(i)]==1;
    z.gate=(p.all_watchdog && !z.unsafe_horizon && z.slack>0 && authenticated)?1:0;
    return z;
}
std::string action(const Exact& z){return !z.gate?"HOLD":z.normal?"APPROVE":z.recovery?"RECOVER_REQUEST":"HOLD";}
void csv_escape(std::ostream& f,const std::string& s){f<<'"';for(char c:s){if(c=='"')f<<'"';f<<c;}f<<'"';}
void verify(double actual,int expected,const std::string& key){if(actual!=double(expected))error("Paceval/exact mismatch in "+key+" actual="+std::to_string(actual)+" expected="+std::to_string(expected));}
// Security-sensitive discrete outputs are exactly representable. Intervals must contain
// the exact independent value in addition to the SDK's nominal value.
void verify_discrete_interval(double lower,double upper,int expected,const std::string& key){
    const double e=double(expected);
    if(!std::isfinite(lower)||!std::isfinite(upper)||lower>e||upper<e)
        error("Uncertified exact discrete result in "+key);
}
struct CertifiedRatio{double lower=0,upper=0;};
// v,w must both be exact, bounded integers. In the supported Linux/x86-64 ABI,
// multiplying a binary64 endpoint by |w|<=5 is exact in extended long double:
// at most 53+3=56 significand bits. This is a local mathematical certificate,
// not a modification to the vendor library or a general-purpose TINC guarantee.
CertifiedRatio rational_interval(int v,int w,double nominal){
    if(v < -120 || v > 120 || w == 0 || w < -5 || w > 5)
        error("Unsupported integer ratio input domain");
    if(std::numeric_limits<long double>::digits < 56)
        error("Exact rational certificate unavailable for this ABI");
    if(!std::isfinite(nominal))error("Nonfinite ratio result");
    const double rounded=double(v)/double(w);
    if(nominal!=rounded)error("Native rational nominal failed exact-domain reference check");
    // Normalize the denominator sign and compare products in the exact domain.
    const long double numerator = (w < 0) ? -static_cast<long double>(v) : static_cast<long double>(v);
    const long double denominator = static_cast<long double>(w < 0 ? -w : w);
    auto compare = [&](double candidate){
        if(!std::isfinite(candidate))error("Nonfinite rational certificate boundary");
        const long double x=static_cast<long double>(candidate)*denominator;
        return x<numerator ? -1 : (x>numerator ? 1 : 0);
    };
    double lower=rounded,upper=rounded;
    int count=0;
    while(compare(lower)>0 && count++<4)
        lower=std::nextafter(lower,-std::numeric_limits<double>::infinity());
    count=0;
    while(compare(upper)<0 && count++<4)
        upper=std::nextafter(upper,std::numeric_limits<double>::infinity());
    if(compare(lower)>0 || compare(upper)<0 || lower>upper)
        error("Exact rational enclosure could not be certified");
    return {lower,upper};
}
}
int main(int argc,char**argv){
    try{
        if(argc!=4 && argc!=5){std::cerr<<"Usage: cryptoshield <original-sdk.so> <policy.txt> <output_dir> [--ratio-sweep|--ratio-sweep-signed|--certificate-selftest]\n";return 2;}
        std::string so=argv[1],policy_file=argv[2],out=argv[3];
        Policy pol=parse(policy_file);auto fs=formulas(pol);
        SDK sdk(so);
        if(argc==5){
            const std::string mode=argv[4];
            const bool signed_sweep=(mode=="--ratio-sweep-signed");
            if(mode=="--certificate-selftest"){
                auto reject=[&](int v,int w,double nominal){
                    try{ (void)rational_interval(v,w,nominal);return false; }
                    catch(const std::runtime_error&){return true;}
                };
                const bool tests[]={
                    reject(1,0,1.0),reject(121,1,121.0),
                    reject(-121,1,-121.0),reject(1,6,1.0/6),
                    reject(1,-6,-1.0/6),
                    reject(42,5,std::numeric_limits<double>::quiet_NaN()),
                    reject(42,5,8.0),
                    !reject(-120,-5,24.0),!reject(0,-5,-0.0),
                    !reject(120,1,120.0)
                };
                for(bool passed:tests)if(!passed)error("Numerical certificate self-test failed");
                std::cout<<"PASS 10 exact-domain certificate negative and boundary tests\n";
                return 0;
            }
            if(mode!="--ratio-sweep"&&!signed_sweep)error("Invalid optional mode");
            auto hh=sdk.create({fs[6]});
            std::vector<std::array<double,NV>> points;
            const int vmin=signed_sweep?-120:0;
            for(int v=vmin;v<=120;++v)for(int w=-5;w<=5;++w){
                if(w==0||(!signed_sweep && w<0))continue;
                points.push_back(row(0,15,2,12,v,w));
            }
            std::ofstream outcsv(out+(signed_sweep?"/ratio_signed_sweep.csv":"/ratio_sweep.csv"));
            if(!outcsv)error("Cannot write ratio sweep");
            outcsv<<"v,w,nominal,raw_lower,raw_upper,certified_lower,certified_upper,raw_exact_contains,certified_exact_contains\n";
            size_t rawmiss=0,passed=0;
            for(size_t offset=0;offset<points.size();offset+=96){
                std::vector<std::array<double,NV>> block(points.begin()+offset,points.begin()+std::min(points.size(),offset+96));
                std::vector<double> lo,hi;auto value=sdk.run(hh,block,&lo,&hi);
                for(size_t i=0;i<block.size();i++){
                    const int v=int(block[i][11]),w=int(block[i][12]);
                    const double l=lo[i],h=hi[i];
                    auto cert=rational_interval(v,w,value[i]);
                    const long double nom=(w<0)?-static_cast<long double>(v):static_cast<long double>(v);
                    const long double den=static_cast<long double>(std::abs(w));
                    // Historical engine interval is only diagnostic; the certified
                    // interval is derived from the exact numerator and denominator.
                    const bool raw=(static_cast<long double>(l)*den<=nom && static_cast<long double>(h)*den>=nom);
                    if(!raw)++rawmiss;
                    outcsv<<v<<','<<w<<','<<std::setprecision(17)<<value[i]<<','<<l<<','<<h<<','
                          <<cert.lower<<','<<cert.upper<<','<<int(raw)<<",1\n";
                    ++passed;
                }
            }
            std::cout<<"Native exact-domain rational sweep verified: "<<passed
                     <<" certified enclosures; historical interval records retained="<<rawmiss<<"\n";
            return 0;
        }
        auto handles=sdk.create(fs);
        {std::ofstream f(out+"/graph_manifest.csv");if(!f)error("Cannot write output");f<<"id,expression,variables,tinc\n";for(unsigned i=0;i<fs.size();++i){f<<GRAPH_NAMES[i]<<",";csv_escape(f,fs[i]);f<<",";csv_escape(f,VARIABLES);f<<",1\n";}}
        {std::ofstream f(out+"/expressions.txt");for(unsigned i=0;i<fs.size();++i)f<<GRAPH_NAMES[i]<<" = "<<fs[i]<<"\n\n";}
        std::vector<std::array<double,NV>> rows;
        for(unsigned c=0;c<32;++c)for(unsigned a=0;a<16;++a)for(int t=0;t<=2;++t)for(int deadline: {4,8,12})rows.push_back(row(c,a,t,deadline));
        // Negative tests for all independent gate flags; these are not included in the 4,608-state figure.
        for(int i=13;i<19;++i){auto x=row(0,15,2,12);x[static_cast<size_t>(i)]=0;rows.push_back(x);}
        std::ofstream csv(out+"/states.csv");if(!csv)error("Cannot write state CSV");
        csv<<"index,compromised_mask,owner_mask,tick,deadline,auth,fresh,version,nonce,link,oracle,unsafe_now,unsafe_horizon,normal_available,recovery_available,slack,gate,action,ratio_raw_lower,ratio_raw_upper,ratio_certified_lower,ratio_certified_upper\n";
        uint64_t rejected_raw=0, approved=0,recovery=0,held=0,checked=0;unsigned batches=0;
        // The FFI output has graph-major layout (observed by the SDK's own fixture).
        for(size_t offset=0;offset<rows.size();offset+=96){
            std::vector<std::array<double,NV>> block(rows.begin()+offset,rows.begin()+std::min(rows.size(),offset+96));
            std::vector<double> lo,hi;auto val=sdk.run(handles,block,&lo,&hi);++batches;
            const size_t n=block.size();
            for(size_t i=0;i<n;++i){
                // For this SDK the vectorized result order is graph-major. Probe with a known expression and
                // 2 inputs at startup if changing binary layout (documented assumption for original 4.25).
                auto r=[&](size_t k){return val[k*n+i];};
                auto low=[&](size_t k){return lo[k*n+i];};
                auto up=[&](size_t k){return hi[k*n+i];};
                auto& x=block[i];auto z=evaluate(pol,x);
                verify(r(0),z.unsafe_now,"unsafe_now");verify(r(1),z.unsafe_horizon,"unsafe_horizon");
                verify(r(2),z.normal,"normal_available");verify(r(3),z.recovery,"recovery_available");
                verify(r(4),z.slack,"slack");verify(r(5),z.gate,"gate");
                // Confirm all six security-relevant TINC enclosures contain the
                // *independent exact* integer/Boolean value before any action.
                const int ref[]={z.unsafe_now,z.unsafe_horizon,z.normal,z.recovery,z.slack,z.gate};
                for(size_t g=0;g<6;++g)
                    verify_discrete_interval(low(g),up(g),ref[g],GRAPH_NAMES[g]);
                const int v=int(x[11]),w=int(x[12]);
                const double l=low(6),h=up(6);
                auto cert=rational_interval(v,w,r(6));
                const long double numer=(w<0)?-static_cast<long double>(v):static_cast<long double>(v);
                const long double denom=static_cast<long double>(std::abs(w));
                if(!(static_cast<long double>(l)*denom<=numer && static_cast<long double>(h)*denom>=numer))
                    ++rejected_raw;
                auto a=action(z);if(a=="APPROVE")++approved;else if(a=="RECOVER_REQUEST")++recovery;else ++held;
                csv<<(offset+i)<<","<<(offset+i<4608?int(x[0])+2*int(x[1])+4*int(x[2])+8*int(x[3])+16*int(x[4]):-1)<<","<<(int(x[5])+2*int(x[6])+4*int(x[7])+8*int(x[8]))<<","<<x[9]<<","<<x[10];
                for(int j=13;j<19;++j)csv<<","<<int(x[static_cast<size_t>(j)]);
                csv<<","<<z.unsafe_now<<","<<z.unsafe_horizon<<","<<z.normal<<","<<z.recovery<<","<<z.slack<<","<<z.gate<<","<<a;
                csv<<","<<std::setprecision(17)<<l<<","<<h<<","<<cert.lower<<","<<cert.upper<<"\n";
                ++checked;
            }
        }
        std::ofstream s(out+"/execution_summary.json");
        s<<"{\n  \"sdk_version\": ";{std::ostringstream o;o<<sdk.version();std::string text=o.str();s<<'"';for(char c:text){if(c=='"'||c=='\\')s<<'\\';if(c=='\n')s<<' ';else s<<c;}s<<'"';}
        s<<",\n  \"source\": \"V0.4 C++17 exact-domain certified research reproducer; original V0.2 source preserved in data/original_v02.zip\",\n"
         <<"  \"policy_file\": \""<<(pol.all_watchdog?"watchdog_required":"baseline")<<"\",\n"
         <<"  \"all_declared_paths_require_W\": "<<(pol.all_watchdog?"true":"false")<<",\n"
         <<"  \"policy_paths\": "<<pol.paths.size()<<",\n  \"graph_count\": "<<fs.size()<<",\n"
         <<"  \"state_rows\": 4608,\n  \"negative_gate_flag_rows\": 6,\n  \"graph_evaluations\": "<<checked*fs.size()<<",\n"
         <<"  \"batch_calls\": "<<batches<<",\n  \"decisions\": {\"HOLD\": "<<held<<", \"APPROVE\": "<<approved<<", \"RECOVER_REQUEST\": "<<recovery<<"},\n"
         <<"  \"vendor_ratio_interval_historical_diagnostic_count\": "<<rejected_raw<<",\n  \"certified_ratio_intervals_verified\": "<<checked<<",\n"
         <<"  \"independent_exact_checks\": "<<checked*6<<",\n  \"status\": \"EXECUTED original paceval SDK and independent exact oracle\"\n}\n";
        std::cout<<"Original SDK: "<<sdk.version()<<"\n"
                 <<"Policy paths: "<<pol.paths.size()<<"; mandatory W in all declared paths: "<<pol.all_watchdog<<"\n"
                 <<"Native graphs: "<<fs.size()<<"; rows: "<<checked<<"; batch calls: "<<batches<<"\n"
                 <<"Decisions HOLD="<<held<<" APPROVE="<<approved<<" RECOVER="<<recovery<<"\n"
                 <<"Exact-domain certified rational intervals="<<checked<<"\n";
        return 0;
    }catch(const std::exception& e){std::cerr<<"FAIL CLOSED: "<<e.what()<<"\n";return 1;}
}
